# 后端服务（Spring Boot）

主服务负责业务数据、权限、预警与报表接口。

## 技术栈
- Spring Boot 3
- MyBatis Plus
- MySQL
- JWT

## 启动方式
```bash
cd backend
mvn spring-boot:run
```
默认端口：8080。

开发模式（跳过鉴权）：
```bash
cd backend
mvn -Dspring-boot.run.profiles=dev spring-boot:run
```

## 配置说明
配置文件：[backend/src/main/resources/application.yml](backend/src/main/resources/application.yml)

关键配置：
- `spring.datasource.url` / `DATABASE_URL`
- `spring.datasource.username` / `DATABASE_USERNAME`
- `spring.datasource.password` / `DATABASE_PASSWORD`
- `security.open` / `SECURITY_OPEN`
- `security.jwt.secret` / `JWT_SECRET`

首次启动前请按顺序执行数据库初始化脚本：
```bash
database/sql/01-init-database.sql
database/sql/02-create-tables.sql
database/sql/03-init-data.sql
database/sql/04-indexes-constraints.sql
```
默认初始化账号：`admin` / `admin123`。

## 健康检查
- `GET /api/health`

## 主要接口（示例）
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/register`
- `GET /api/dashboard/overview`
- `GET /api/dashboard/refresh`
- `GET /api/dashboard/report`
- `GET /api/dashboard/detail?topic=xxx`
- `GET /api/data-sources/overview`
- `GET /api/data-sources/list`
- `GET /api/data-models/list`
- `GET /api/rectification/summary`
- `GET /api/rectification/tasks`
- `GET /api/reports/list`
- `POST /api/reports/generate`
- `GET /api/integration/status`
- `GET /api/integration/list`
- `GET /api/integration/hooks`
- `GET /api/warning/summary`
- `GET /api/warning/list`
- `GET /api/system/config`
- `POST /api/system/config`
- `GET /api/system/users`
- `GET /api/system/roles`
- `GET /api/system/permissions`
- `GET /api/system/logins`
- `GET /api/system/updates`
- `GET /api/system/announcements`

完整接口见：[docs/03-开发文档/API文档/后端API文档.md](docs/03-开发文档/API文档/后端API文档.md)
