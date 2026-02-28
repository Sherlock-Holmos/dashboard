# AI 服务 API 文档

## 统一说明
AI 服务基于 FastAPI，默认端口 8000。

## 认证
### POST /api/auth/login
请求体：
```json
{ "username": "admin", "password": "***" }
```
响应：
```json
{ "access_token": "..." }
```

### GET /api/auth/me
返回当前用户信息。

需要鉴权的接口请携带 `Authorization: Bearer <token>`。

## 仪表盘
### GET /api/dashboard/overview
返回仪表盘总览数据。

### GET /api/dashboard/refresh
刷新仪表盘数据。

### GET /api/dashboard/report
生成报告内容。

### GET /api/dashboard/detail?topic=xxx
返回钻取明细。

## 健康检查
### GET /api/health
返回服务状态。
