# TeamTools 部署文档

## 项目概述

TeamTools 是一个团队工具集，包含三个核心功能：

| 功能 | 说明 |
|------|------|
| 文档转换 | 支持多种文档格式转换为 Markdown |
| SQL生成 | 快速生成常用业务 SQL |
| 票版调试 | 可视化调试票版模板 |

## 环境要求

### 后端环境
- Python 3.10+
- SQLite (开发环境) / SQL Server (生产环境)

### 前端环境
- Node.js 18+
- npm 9+ 或 pnpm 8+

## 开发环境部署

### 1. 后端部署

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# macOS/Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置必要的环境变量

# 启动开发服务器
uvicorn app.main:app --reload --port 9002
```

### 2. 前端部署

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
# 或使用 pnpm
pnpm install

# 启动开发服务器
npm run dev
```

### 3. 访问地址

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:3000 |
| 后端 API | http://localhost:9002 |
| API 文档 | http://localhost:9002/docs |

## 生产环境部署

### 1. 后端部署

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 使用 Gunicorn 运行
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:9002
```

### 2. 前端构建

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 构建生产版本
npm run build

# 构建产物位于 dist 目录，可部署到 Nginx 等 Web 服务器
```

### 3. Nginx 配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /path/to/TeamTools/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端 API 代理
    location /api/ {
        proxy_pass http://127.0.0.1:9002/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### 4. 使用 Docker 部署 (可选)

```dockerfile
# backend/Dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 9002

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9002"]
```

```bash
# 构建并运行后端容器
docker build -t teamtools-backend ./backend
docker run -d -p 9002:9002 --env-file ./backend/.env teamtools-backend
```

## 目录结构

```
TeamTools/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API 路由
│   │   ├── skills/          # 技能模块
│   │   ├── config.py        # 配置
│   │   └── main.py          # 主入口
│   ├── .env                 # 环境变量
│   └── requirements.txt    # Python 依赖
│
├── frontend/
│   ├── src/
│   │   ├── components/      # 组件
│   │   ├── views/           # 页面视图
│   │   ├── router/         # 路由配置
│   │   ├── App.vue
│   │   └── main.ts
│   ├── dist/               # 构建产物 (生产环境)
│   ├── package.json
│   └── vite.config.ts
│
└── README.md
```

## 环境变量配置

### 后端 (.env)

```bash
# 服务配置
HOST=0.0.0.0
PORT=9002

# 数据库配置 (如需要)
DATABASE_URL=sqlite:///./teamtools.db

# 日志配置
LOG_LEVEL=INFO
```

### 前端

前端默认配置在 `vite.config.ts` 中，如需自定义可创建 `.env` 文件：

```bash
VITE_API_BASE_URL=/api/v1
```

## 常见问题

### 1. 前端无法连接后端 API

检查 `vite.config.ts` 中的代理配置是否正确指向后端地址。

### 2. SQL 生成功能报错

确保数据库连接配置正确，SQL Server 需要安装对应的 ODBC 驱动。

### 3. 文档转换失败

检查是否安装了所需的文档处理库 (如 python-docx, pyexcel-xlsx 等)。

### 4. 票版调试无响应

确认票版模板文件路径正确，且权限配置无误。

## 更新日志

### v2.0.0
- 移除付款信息生成功能
- 优化 SQL 生成器
- 改进前端界面

### v1.0.0
- 初始版本
- 支持文档转换、SQL生成、票版调试三个功能