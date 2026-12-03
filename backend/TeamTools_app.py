"""
TeamTools 打包入口（生产态）
把 FastAPI + 前端 dist 静态文件合并成一个 ASGI app。

与开发态 main.py 的区别：
  - 路由前缀统一到 /api（前端 dist 的 axios 直接请求 /api/v1/... 即可）
  - 根路径 / 挂载 frontend_dist 目录
  - 启动时后台拉起 uvicorn，健康检查通过后自动打开浏览器
  - 主进程等待 Ctrl+C，收到后优雅关闭 uvicorn（浏览器关不关无关）

运行方式：
  开发测试:  python TeamTools_app.py
  PyInstaller: pyinstaller TeamTools.spec
"""

import os
import sys
import time
import threading
import subprocess
import webbrowser
import asyncio

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles


# ---------------- 路径：适配源码运行 & PyInstaller 打包 ----------------
def _base_dir() -> str:
    if getattr(sys, 'frozen', False):
        # PyInstaller 打包后：sys.executable 指向 exe，sys._MEIPASS 指向临时解包目录
        # onedir 模式下，附加数据通过 AddBinary 放置到 exe 同级
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def _resource_dir(rel: str) -> str:
    """优先从 frozen 的 AddBinary 位置找；找不到再从 base_dir 下找（源码运行）。"""
    if getattr(sys, 'frozen', False):
        # sys._MEIPASS 是 PyInstaller 的内部资源根
        meipass = getattr(sys, '_MEIPASS', _base_dir())
        cand = os.path.join(meipass, rel)
        if os.path.exists(cand):
            return cand
    return os.path.join(_base_dir(), rel)


# 导入业务路由（触发 app/skills 下的 register_skill 副作用）
from app.api.v1 import doc, sql, print_debug, schedule  # noqa: E402
from app.skills import doc_converter, sql_generator, print_debug as print_debug_skill  # noqa: E402,F401


# ---------------- 组装 FastAPI app ----------------
app = FastAPI(title="TeamTools API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 与开发态 main.py 保持一致的路由前缀，前端 axios 直接请求 /api/v1/... 即可
app.include_router(doc.router,         prefix="/api/v1/doc",    tags=["文档转换"])
app.include_router(sql.router,         prefix="/api/v1/sql",    tags=["SQL生成"])
app.include_router(print_debug.router, prefix="/api/v1/print",  tags=["票版调试"])
app.include_router(schedule.router,    prefix="/api/v1/schedule", tags=["排期检查"])


@app.get("/health")
async def health():
    return {"status": "healthy"}


# 根路径挂载前端 dist 静态文件（FastAPI 自身的 /api/* 路由优先匹配，剩余交给 StaticFiles）
class NoCacheStaticFiles(StaticFiles):
    """
    禁止浏览器缓存 + 强制 MIME type 正确 + 不返回 304。

    三层保险：
      1. Cache-Control 头：禁止浏览器缓存，彻底消除旧 HTML/旧 chunk 命中的可能
      2. 显式 Content-Type 兜底：StaticFiles 偶发把 .js 识别成 text/plain，
         Chrome 对 <script type="module"> 强制要求 JS MIME type, text/plain 直接拒绝 → 白屏
      3. 永远 200：即使客户机带着旧的 If-None-Match 来, 也返回完整 200 内容
    """

    _FORCE_MIME = {
        ".js": "application/javascript; charset=utf-8",
        ".mjs": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".svg": "image/svg+xml",
        ".ico": "image/x-icon",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".woff": "font/woff",
        ".woff2": "font/woff2",
        ".ttf": "font/ttf",
        ".eot": "application/vnd.ms-fontobject",
        ".otf": "font/otf",
    }

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)

        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"

        # 兜底 MIME type: 按文件扩展名覆盖 StaticFiles 推断结果
        name = os.path.basename(path.lower())
        dot = name.rfind(".")
        if dot >= 0:
            ext = name[dot:]
            if ext in self._FORCE_MIME:
                response.headers["Content-Type"] = self._FORCE_MIME[ext]

        return response

    def is_not_modified(self, request_headers, response_headers) -> bool:
        # 强制不走 304 分支：即使客户机带着旧的 If-None-Match 来, 也返回完整 200 内容
        return False


_dist_dir = _resource_dir("frontend_dist")
if os.path.isdir(_dist_dir):
    app.mount("/", NoCacheStaticFiles(directory=_dist_dir, html=True), name="frontend")
    print(f"[TeamTools] 前端静态文件: {_dist_dir}")
else:
    print(f"[TeamTools] 未找到前端 dist 目录: {_dist_dir}")


# ---------------- 启动逻辑 ----------------
HOST = "127.0.0.1"
PORT = 9002
LOCAL_URL = f"http://{HOST}:{PORT}/"
HEALTH_URL = f"http://{HOST}:{PORT}/health"


def _wait_for_server(timeout: float = 10.0) -> bool:
    """等 uvicorn 起来：轮询 /health。"""
    import urllib.request
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(HEALTH_URL, timeout=1.0) as r:
                if r.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(0.2)
    return False


def _open_browser_when_ready() -> None:
    if _wait_for_server(10.0):
        # 在 URL 上加一个每次启动都不同的 query 参数 —— 彻底绕过浏览器对 index.html 的缓存。
        # 否则测试机覆盖安装后, 浏览器会命中它自己内存里的旧 HTML(里面写死上一版的 chunk hash),
        # 再去请求已经不存在的 index-DJBgm5js.js → 404 → 白屏。
        fresh_url = f"{LOCAL_URL}?v={int(time.time())}"
        print(f"[TeamTools] 服务启动成功, 打开浏览器: {fresh_url}")
        try:
            webbrowser.open(fresh_url, new=2)
        except Exception as e:
            print(f"[TeamTools] 打开浏览器失败(非致命): {e}")
    else:
        print(f"[TeamTools] 等待服务超时, 请手动访问: {LOCAL_URL}")


def run() -> None:
    """主入口：起 uvicorn 后台线程 → 等健康检查 → 开浏览器 → 阻塞到 Ctrl+C → 停。"""
    server = uvicorn.Server(
        uvicorn.Config(
            app,
            host=HOST,
            port=PORT,
            log_level="info",
        )
    )

    # uvicorn.run() 会阻塞，所以放到后台线程
    server_thread = threading.Thread(target=server.run, daemon=True)
    server_thread.start()

    # 另起一个线程等服务起来再开浏览器
    threading.Thread(target=_open_browser_when_ready, daemon=True).start()

    print(f"[TeamTools] 已启动, 监听 {LOCAL_URL}")
    print("[TeamTools] 关闭此窗口即可停止 (或 Ctrl+C)")

    try:
        # 让主线程保持活着，直到进程被终止
        while server_thread.is_alive():
            server_thread.join(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        print("[TeamTools] 正在停止...")
        try:
            server.should_exit = True
        except Exception:
            pass
        # 给 uvicorn 一点时间优雅关闭
        server_thread.join(timeout=3.0)
        print("[TeamTools] 已停止")


if __name__ == "__main__":
    run()
