# 前端 API 文档

前端通过 [frontend/src/utils/apiClient.js](frontend/src/utils/apiClient.js) 调用接口。

## 统一说明
- 所有接口使用统一返回结构：`{ success, data, message }`
- 登录成功后会自动携带 `Authorization: Bearer <token>`
- Mock 模式通过请求头传递场景与账号信息

## Mock 头
- `X-Mock-Scenario`：`baseline` / `overdue` / `recovery`
- `X-Mock-Account`：`admin` / `analyst` / `operator` / `viewer`

## 认证
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/register`

## 数据融合
- `GET /api/data-sources/overview`
- `GET /api/data-sources/list`
- `GET /api/data-models/list`

## 整改管理
- `GET /api/rectification/summary`
- `GET /api/rectification/tasks`
- `POST /api/rectification/assign`
- `POST /api/rectification/close`

## 报告中心
- `GET /api/reports/list`
- `POST /api/reports/generate`

## 系统集成
- `GET /api/integration/status`
- `GET /api/integration/list`
- `GET /api/integration/hooks`

## 预警中心
- `GET /api/warning/summary`
- `GET /api/warning/list`
- `POST /api/warning/ack`
- `POST /api/warning/resolve`

## 系统管理
- `GET /api/system/config`
- `POST /api/system/config`
- `GET /api/system/users`
- `POST /api/system/users/update`
- `GET /api/system/roles`
- `GET /api/system/permissions`
- `GET /api/system/logins`
- `GET /api/system/operations`
- `GET /api/system/updates`
- `GET /api/system/announcements`
- `POST /api/system/announcements`

## 仪表板管理
- `GET /api/dashboards`
- `POST /api/dashboards`
- `POST /api/dashboards/share`
- `POST /api/dashboards/publish`
- `POST /api/dashboards/copy`
- `POST /api/dashboards/move`
- `POST /api/dashboards/rename`
- `POST /api/dashboards/delete`

## AI 分析
- `GET /api/ai/summary`
- `GET /api/ai/predictions`
- `POST /api/ai/train`

## 说明
- Mock 端点实现见 [frontend/src/mocks/handlers.js](frontend/src/mocks/handlers.js)
