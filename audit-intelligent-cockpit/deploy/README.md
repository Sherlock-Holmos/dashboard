# 部署说明（Deploy）

包含 Docker、Nginx、Kubernetes 与 CI 配置示例。

## Docker Compose

### 生产镜像组合（docker-compose.yml）
```bash
docker compose -f docker-compose.yml up -d
```

### 开发服务组合（docker-compose.dev.yml）
```bash
docker compose -f docker-compose.dev.yml up -d
```

默认端口：
- 前端：5173
- 后端：8080
- AI 服务：8000

## 脚本入口
脚本位于 [deploy/scripts](deploy/scripts)：
- `start.sh` / `stop.sh`：启动与停止（占位）
- `deploy.sh`：部署流程（占位）
- `backup.sh`：备份流程（占位）

## 反向代理
Nginx 示例配置见 [deploy/nginx/nginx.conf](deploy/nginx/nginx.conf)。

## 环境变量建议
- `DATABASE_URL` / `DATABASE_USERNAME` / `DATABASE_PASSWORD`
- `JWT_SECRET` / `JWT_EXPIRE_MINUTES`
- `SECURITY_OPEN`（仅开发环境建议）
