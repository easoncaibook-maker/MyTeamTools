# TeamTools - 团队工具集

包含三个核心功能：
- 📄 文档转换 - 支持多种文档格式转换为 Markdown
- 💾 SQL生成 - 快速生成常用业务 SQL
- 🖨️ 票版调试 - 可视化调试票版模板

## 快速启动

### 后端
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 9002
```

### 前端
```bash
cd frontend
npm install
npm run dev
```

### 访问地址
- 前端：http://localhost:3000
- 后端：http://localhost:9002