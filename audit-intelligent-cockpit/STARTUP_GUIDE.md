# 🚀 Audit Intelligence Cockpit - 启动指南

> 一键快速启动完整的审计智能驾驶舱系统

## 📋 快速开始

### Windows 用户 - 三种启动方式

#### 方式 1️⃣: 双击启动（英文版，推荐）
```
直接双击项目根目录下的 START_ALL.bat 文件
```

#### 方式 2️⃣: 双击启动（中文版）
```
直接双击项目根目录下的 START_ALL_CN.bat 文件
```

#### 方式 3️⃣: PowerShell 启动（更灵活）
```powershell
# 打开 PowerShell，进入项目目录
cd d:\Project\dashboard\audit-intelligent-cockpit

# 英文版启动脚本
.\START_ALL.ps1

# 中文版启动脚本
.\START_ALL_CN.ps1
```

**PowerShell 参数选项:**
```powershell
# 仅编译，不启动服务
.\START_ALL.ps1 -BuildOnly

# 跳过编译，直接启动
.\START_ALL.ps1 -SkipBuild
```

### Linux / macOS 用户

```bash
# 给脚本执行权限
chmod +x start_all.sh

# 运行脚本
./start_all.sh
```

---

## 🎯 服务访问地址

启动完成后，可以访问以下地址：

| 服务 | 地址 | 端口 |
|------|------|------|
| **Dashboard (UI)** | http://localhost:5173 | 5173 |
| **Backend API** | http://localhost:8080 | 8080 |
| **Data Service** | http://localhost:8081 | 8081 |
| **Message Center** | http://localhost:8082 | 8082 |

### 健康检查 API

```bash
# 检查后端服务状态
curl http://localhost:8080/api/health

# 返回示例
{"success":true,"data":"ok"}
```

---

## ✅ 系统要求

确保已安装以下依赖：

- **Java**: JDK 17+ （使用 `java -version` 检查）
- **Maven**: 3.6.0+ （使用 `mvn -v` 检查）
- **Node.js**: 16+ （使用 `node -v` 检查）
- **MySQL**: 8.0+ （可选，如需数据库持久化）

### 快速检查
```bash
# Windows (PowerShell) / Linux / macOS (Bash)
java -version
mvn -version
node -version
```

---

## 📁 项目结构

```
audit-intelligent-cockpit/
├── backend/                    # 主服务 (8080)
├── data-service/              # 数据处理 (8081)
├── message-center/            # 消息服务 (8082)
├── frontend/                  # Vue3 前端 (5173)
├── START_ALL.ps1             # English PowerShell 启动脚本
├── START_ALL.bat             # English Batch 启动脚本
├── START_ALL_CN.ps1          # 中文 PowerShell 启动脚本
├── START_ALL_CN.bat          # 中文 Batch 启动脚本
├── start_all.sh              # Linux/macOS 启动脚本
├── CVE_FIX_REPORT.md         # 安全修复报告
└── logs/                     # 服务日志输出
```

---

## 🔍 故障排查

### 错误: PowerShell 脚本执行权限问题

```powershell
# 设置执行策略（首次使用）
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 错误: "端口已被占用"

```powershell
# Windows - 查看占用端口的进程
netstat -ano | findstr :8080

# 杀死占用的进程
taskkill /PID <PID> /F
```

```bash
# Linux/macOS - 查看占用端口的进程
lsof -i :8080

# 杀死占用的进程
kill -9 <PID>
```

### 错误: "Maven 编译失败"

```bash
# 清理 Maven 缓存
mvn clean

# 重新下载依赖
mvn dependency:resolve
```

### 错误: "Node 模块缺失"

```bash
cd frontend
npm install
cd ..
```

### 查看服务日志

```bash
# Windows
type logs\backend.log
type logs\data-service.log
type logs\message-center.log
type logs\frontend.log

# Linux/macOS
cat logs/backend.log
cat logs/data-service.log
cat logs/message-center.log
cat logs/frontend.log
```

---

## 🛡️ 安全信息

本项目已完成全面的 CVE 安全漏洞修复，详见 [CVE_FIX_REPORT.md](CVE_FIX_REPORT.md)

主要安全加固措施：
- ✅ Spring Boot 升级到 3.5.0
- ✅ Tomcat 版本指定为 10.1.50
- ✅ MySQL 连接器升级到 8.4.0
- ✅ Jackson 流读约束配置（防 DoS）
- ✅ 请求大小限制（10MB）
- ✅ JWT 认证集成

---

## 🔄 开发工作流

### 仅编译项目
```bash
mvn clean package -DskipTests
```

### 启动单个服务
```bash
# 启动 Backend
java -jar backend/target/backend-0.1.0.jar

# 启动 Data Service
java -jar data-service/target/data-service-0.1.0.jar

# 启动 Message Center
java -jar message-center/target/message-center-0.1.0.jar

# 启动 Frontend (开发模式)
cd frontend && npm run dev
```

### 生产环境构建
```bash
# 前端生产构建
cd frontend
npm run build

# 构建结果在 dist/ 目录
```

---

## 📞 支持与反馈

如遇问题，请：
1. 检查日志文件（logs 目录）
2. 确认系统环境要求
3. 查看 README.md 中的详细说明
4. 提交 Issue 或联系技术支持

---

## 📝 更新日志

### 当前版本
- ✨ 新增：一键启动脚本（四种脚本版本：START_ALL.bat/ps1、START_ALL_CN.bat/ps1）
- 🔒 修复：35+ CVE 安全漏洞
- 📦 优化：多服务编排和健康检查
- 🐛 修复：PowerShell 脚本编码问题

详见 [CHANGELOG.md](CHANGELOG.md)

---

**祝您使用愉快！🎉**

Last Updated: 2024

