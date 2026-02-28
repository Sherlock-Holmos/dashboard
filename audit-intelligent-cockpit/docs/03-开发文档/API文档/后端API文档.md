# 后端 API 文档

## 统一返回
```json
{
	"success": true,
	"data": {},
	"message": ""
}
```

## 认证
### POST /api/auth/login
请求体：
```json
{ "username": "admin", "password": "***" }
```
响应：token 与用户信息。

### GET /api/auth/me
获取当前用户信息。

### POST /api/auth/register
注册账号（需提供 username、email、dept、password）。

## 仪表盘
### GET /api/dashboard/overview
获取总览数据。

### GET /api/dashboard/refresh
刷新总览数据。

### GET /api/dashboard/report
生成报告摘要。

### GET /api/dashboard/detail?topic=xxx
获取钻取明细。

## 数据融合
### GET /api/data-sources/overview
数据源统计概览。

### GET /api/data-sources/list
数据源清单。

### GET /api/data-models/list
数据模型清单。

## 整改管理
### GET /api/rectification/summary
整改统计概览。

### GET /api/rectification/tasks
整改任务列表。

### POST /api/rectification/assign
派发整改任务。

### POST /api/rectification/close
闭环整改任务。

## 报告中心
### GET /api/reports/list
报告列表。

### POST /api/reports/generate
生成报告。

## 系统集成
### GET /api/integration/status
集成系统概览。

### GET /api/integration/list
集成系统列表。

### GET /api/integration/hooks
集成推送配置列表。

## 预警中心
### GET /api/warning/summary
预警统计概览。

### GET /api/warning/list
预警记录列表。

### POST /api/warning/ack
确认预警。

### POST /api/warning/resolve
关闭预警。

## 系统配置
### GET /api/system/config
获取系统配置。

### POST /api/system/config
保存系统配置。

### GET /api/system/config/dashboard
获取仪表盘配置。

### POST /api/system/config/dashboard
保存仪表盘配置。

### GET /api/system/config/ai
获取 AI 配置。

### POST /api/system/config/ai
保存 AI 配置。

### GET /api/system/roles
角色列表。

### GET /api/system/permissions
权限列表。

### GET /api/system/logins
登录日志。

### GET /api/system/operations
操作日志。

### GET /api/system/updates
更新记录。

### GET /api/system/announcements
公告列表。

### POST /api/system/announcements
新增公告。

## 仪表板管理
### GET /api/dashboards
仪表板列表。

### POST /api/dashboards
创建仪表板。

### POST /api/dashboards/share
分享仪表板。

### POST /api/dashboards/publish
发布仪表板。

### POST /api/dashboards/copy
复制仪表板。

### POST /api/dashboards/move
移动仪表板。

### POST /api/dashboards/rename
重命名仪表板。

### POST /api/dashboards/delete
删除仪表板。

## AI
### GET /api/ai/summary
AI 概览与指标。

### GET /api/ai/predictions
预测列表。

### POST /api/ai/train
触发训练。

## 用户与部门
### GET /api/system/users
### POST /api/system/users
### DELETE /api/system/users/{id}

### GET /api/system/departments
### POST /api/system/departments
### DELETE /api/system/departments/{id}

## 预警
### GET /api/warning/rules
### POST /api/warning/rules
### DELETE /api/warning/rules/{id}

### GET /api/warning/records

## 报表
### GET /api/report/templates
### POST /api/report/templates
### DELETE /api/report/templates/{id}

### GET /api/report/records

## 健康检查
### GET /api/health
