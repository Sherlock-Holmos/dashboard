# AI 服务（FastAPI）

提供登录、仪表盘 AI 分析、报告与明细数据的 FastAPI 服务，可独立部署或替换为企业内部模型服务。

## 运行方式
```bash
cd ai-service
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## 配置说明
配置文件：[ai-service/app/config.py](ai-service/app/config.py)

默认：
- `DATABASE_URL=sqlite:///./dashboard.db`
- `JWT_SECRET=change-me`
- `ALLOWED_ORIGINS=http://localhost:5173`

## 健康检查
- `GET /api/health`

## 主要接口
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET /api/dashboard/overview`
- `GET /api/dashboard/refresh`
- `GET /api/dashboard/report`
- `GET /api/dashboard/detail?topic=xxx`

完整接口见：[docs/03-开发文档/API文档/AI服务API文档.md](docs/03-开发文档/API文档/AI服务API文档.md)
