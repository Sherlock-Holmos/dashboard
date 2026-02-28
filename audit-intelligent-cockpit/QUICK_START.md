# 🎯 快速参考卡

## 立即启动

### Windows（选择一种）
```
方式1: 双击 START_ALL.bat （英文界面）
方式2: 双击 START_ALL_CN.bat （中文界面）
方式3: PowerShell 运行 .\START_ALL.ps1
```

### Linux/macOS
```bash
chmod +x start_all.sh
./start_all.sh
```

---

## 访问地址

| 服务 | URL |
|------|-----|
| 🎨 **前端** | http://localhost:5173 |
| 🔌 **API** | http://localhost:8080 |
| 📊 **数据** | http://localhost:8081 |
| 💬 **消息** | http://localhost:8082 |

---

## 环境检查

```bash
java -version      # JDK 17+
mvn -version       # Maven 3.6.0+
node -version      # Node 16+
```

---

## 常用命令

### 仅编译
```bash
# 英文版
.\START_ALL.ps1 -BuildOnly

# 中文版
.\START_ALL_CN.ps1 -BuildOnly
```

### 跳过编译启动
```bash
.\START_ALL.ps1 -SkipBuild
.\START_ALL_CN.ps1 -SkipBuild
```

### 查看日志
```
logs/backend.log
logs/data-service.log
logs/message-center.log
logs/frontend.log
```

---

## 端口占用处理

### Windows
```powershell
netstat -ano | findstr :PORT
taskkill /PID <PID> /F
```

### Linux/macOS
```bash
lsof -i :PORT
kill -9 <PID>
```

---

## 脚本说明

| 脚本 | 说明 |
|------|------|
| START_ALL.bat | 英文版一键启动（推荐） |
| START_ALL_CN.bat | 中文版一键启动 |
| START_ALL.ps1 | 英文版 PowerShell（灵活参数） |
| START_ALL_CN.ps1 | 中文版 PowerShell |
| start_all.sh | Linux/macOS 启动 |

---

## 更多帮助

详见 **STARTUP_GUIDE.md** 完整文档

---

**提示**: 首次启动可能需要 2-5 分钟，请耐心等待 ⏳
