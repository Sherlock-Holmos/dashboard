# 审计整改智能驾驶舱

面向审计整改业务的智能驾驶舱，提供总览仪表盘、AI 预测分析、预警处置、系统配置与多角色权限控制。

## 核心能力
- 多源数据采集与融合，形成统一数据视图
- 审计整改全流程管理（任务分配、进度、责任与结果）
- AI 预测分析、异常检测与智能预警
- 多维 KPI 仪表盘与趋势分析
- 自动化报告生成与导出
- 角色权限与协同管理
- 系统集成与接口扩展
- 前端 Mock 模式独立演示

## 技术栈
- 前端：Vue 3、Vite、Element Plus、ECharts、MSW
- 后端：Spring Boot 3、MyBatis Plus、MySQL、JWT
- AI 服务：FastAPI、SQLAlchemy、Uvicorn
- 运维：Docker、Docker Compose、Nginx、Prometheus/Grafana/Alertmanager

## 目录结构
- frontend：前端 UI
- backend：Spring Boot 主服务
- ai-service：AI 服务
- data-service：数据同步/ETL（脚手架）
- message-center：消息中心/WebSocket（脚手架）
- monitor：观测栈配置
- database：数据库脚本与迁移
- deploy：部署与容器化配置
- docs：项目文档
- scripts：运维脚本

## 快速开始

### 数据库初始化（首次必做）
按顺序执行初始化脚本：
```bash
database/sql/01-init-database.sql
database/sql/02-create-tables.sql
database/sql/03-init-data.sql
database/sql/04-indexes-constraints.sql
```
默认初始化账号：`admin` / `admin123`。

### 前端 Mock 独立运行
```bash
npm --prefix frontend install
npm --prefix frontend run dev:mock
```
浏览器访问 `http://localhost:5173/`。

### 前端接入后端
```bash
npm --prefix frontend install
npm --prefix frontend run dev
```
默认代理 `http://localhost:8080`，见 frontend/vite.config.js。

### 后端服务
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

### AI 服务
```bash
cd ai-service
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
默认端口：8000。

## 环境变量

### 前端
- `VITE_USE_MOCK`：true/false，启用 Mock 模式
- `VITE_API_BASE_URL`：API 基础地址，默认空字符串

### 后端（application.yml）
- `DATABASE_URL`：MySQL 连接串
- `DATABASE_USERNAME` / `DATABASE_PASSWORD`
- `SECURITY_OPEN`：true/false，是否跳过鉴权（开发用）
- `JWT_SECRET` / `JWT_EXPIRE_MINUTES`

### AI 服务（ai-service/app/config.py）
- `DATABASE_URL`：默认 sqlite
- `JWT_SECRET` / `ACCESS_TOKEN_EXPIRE_MINUTES`
- `ALLOWED_ORIGINS`：CORS 允许来源

## 文档索引
- 需求文档：[docs/01-需求文档](docs/01-需求文档)
- 设计文档：[docs/02-设计文档](docs/02-设计文档)
- 开发文档：[docs/03-开发文档](docs/03-开发文档)
- 测试文档：[docs/04-测试文档](docs/04-测试文档)
- 用户文档：[docs/05-用户文档](docs/05-用户文档)
- 其他资料：[docs/07-其他文档](docs/07-其他文档)

## 说明
- data-service、message-center 为可扩展脚手架，默认不参与主流程。
- AI 服务为独立服务，可按需部署或替换为内部模型服务。
