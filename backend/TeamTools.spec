# -*- mode: python ; coding: utf-8 -*-
r"""
TeamTools PyInstaller 配置 (onedir)

先清理上一版打包残留 —— 防止 StaticFiles 暴露旧 chunk 导致浏览器 MIME 拒绝:
    StaticFiles 按目录里所有文件列响应, 如果 assets/ 里残留了上一版的 chunk,
    覆盖安装后浏览器有可能先请求到旧 hash, 而 StaticFiles 偶发把 .js 识别成 text/plain,
    Chrome 对 <script type="module"> 强制要求 JS MIME → text/plain 直接拒绝 → 白屏。
"""
import os
import sys
import shutil

PROJECT_ROOT = os.path.dirname(os.path.abspath(SPECPATH))
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")
FRONTEND_DIST = os.path.join(PROJECT_ROOT, "frontend", "dist")

# 把 backend 加进 sys.path 以便打包时 import app 包
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# --- 打包前强制清理上一版产物 ---
# PyInstaller --clean 只会清自己的 COLLECT 表, 不会删 dist/TeamTools 里的残留文件
# 这里只清 backend/dist/TeamTools (上一版 PyInstaller 产物目录, 可能残留旧 chunk)
# frontend/dist/assets 的清理交给 shell 里 vite build 之前手动做 (vite 会自己重建)
# 注意: 不要在这里删 frontend/dist/assets —— 因为 spec 后面 all_datas.append((FRONTEND_DIST,...))
#       是在 import 阶段执行的, 如果 assets 已经被删, PyInstaller 就只会打进 index.html
for stale_dir in [
    os.path.join(BACKEND_DIR, "dist", "TeamTools"),
]:
    if os.path.isdir(stale_dir):
        shutil.rmtree(stale_dir)
        print(f"[spec] 已清理: {stale_dir}")
    else:
        print(f"[spec] 不存在,跳过清理: {stale_dir}")

block_cipher = None


def _collect_all(name: str) -> list:
    """把一个包的所有文件（包括 .dll/.pyd/.py/.txt/.json 等）都收进来。"""
    from PyInstaller.utils.hooks import collect_all
    datas, binaries, hidden = collect_all(name)
    return datas, binaries, hidden


all_datas = []
all_binaries = []
all_hidden = []

# markitdown 依赖一堆内部包
try:
    d, b, h = _collect_all("markitdown")
    all_datas += d; all_binaries += b; all_hidden += h
except Exception as e:
    print(f"[spec] collect markitdown 跳过: {e}")

# openpyxl 有 schema 文件
try:
    d, b, h = _collect_all("openpyxl")
    all_datas += d; all_binaries += b; all_hidden += h
except Exception as e:
    print(f"[spec] collect openpyxl 跳过: {e}")

# python-docx 有样式模板
try:
    d, b, h = _collect_all("docx")
    all_datas += d; all_binaries += b; all_hidden += h
except Exception as e:
    print(f"[spec] collect docx 跳过: {e}")

# python-pptx
try:
    d, b, h = _collect_all("pptx")
    all_datas += d; all_binaries += b; all_hidden += h
except Exception as e:
    print(f"[spec] collect pptx 跳过: {e}")

# 前端 dist 整个目录塞进去，运行时从 sys._MEIPASS/frontend_dist 挂载
if os.path.isdir(FRONTEND_DIST):
    # 目标位置: exe 同级目录下的 frontend_dist/
    all_datas.append((FRONTEND_DIST, "frontend_dist"))
    print(f"[spec] 包含前端 dist: {FRONTEND_DIST}")
else:
    print(f"[spec] 警告: 前端 dist 未找到 {FRONTEND_DIST}, 请先 'npm run build'")


a = Analysis(
    ["TeamTools_app.py"],
    pathex=[BACKEND_DIR],
    binaries=all_binaries,
    datas=all_datas,
    hiddenimports=[
        "uvicorn",
        "uvicorn.logging",
        "uvicorn.loops",
        "uvicorn.loops.auto",
        "uvicorn.protocols",
        "uvicorn.protocols.http",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets",
        "uvicorn.protocols.websockets.auto",
        "uvicorn.lifespan",
        "uvicorn.lifespan.on",
        "fastapi",
        "starlette",
        "starlette.middleware.cors",
        "starlette.middleware.base",
        "starlette.routing",
        "starlette.staticfiles",
        "app",
        "app.main",
        "app.config",
        "app.api",
        "app.api.v1",
        "app.api.v1.doc",
        "app.api.v1.sql",
        "app.api.v1.print_debug",
        "app.skills",
        "app.skills.doc_converter",
        "app.skills.sql_generator",
        "app.skills.print_debug",
        "core",
        "core.skill_registry",
        "python_multipart",
        "multipart",
        "pydantic",
        "pydantic_settings",
        "httpx",
        "httpcore",
        "certifi",
        "charset_normalizer",
        "idna",
        "sniffio",
        "anyio",
        "h11",
        "httptools",
        "python_docx",
        "python_pptx",
        "openpyxl",
        "python_dateutil",
        *all_hidden,
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 打包不用的东西，缩小体积
        "tkinter", "PyQt5", "PyQt6", "PySide2", "PySide6",
        "matplotlib", "scipy", "sklearn", "pandas", "numpy",
        "IPython", "jupyter", "notebook", "pytest",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="TeamTools",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,       # 显示控制台窗口（日志 / 关闭即停）
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="TeamTools",
)
