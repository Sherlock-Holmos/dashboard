# 启动脚本说明

本项目提供多个启动脚本，可根据需要选择使用。

## Windows 用户

### START_ALL.bat（推荐）
- **语言**: 英文
- **使用**: 直接双击或 `cmd` 运行
- **特点**: 最简单，无需配置
- **适合**: 首次使用、快速启动

### START_ALL_CN.bat
- **语言**: 中文
- **使用**: 直接双击或 `cmd` 运行
- **特点**: 中文界面提示
- **适合**: 偏好中文界面的用户

### START_ALL.ps1
- **语言**: 英文
- **使用**: `powershell -NoProfile -ExecutionPolicy Bypass -File ".\START_ALL.ps1"`
- **特点**: 支持灵活参数选项
- **参数**:
  - `-BuildOnly`: 仅编译，不启动服务
  - `-SkipBuild`: 跳过编译，直接启动已编译的版本

### START_ALL_CN.ps1
- **语言**: 中文
- **使用**: `powershell -NoProfile -ExecutionPolicy Bypass -File ".\START_ALL_CN.ps1"`
- **特点**: 中文界面，支持灵活参数
- **参数**: 同上

## Linux / macOS 用户

### start_all.sh
- **语言**: 英文
- **使用**: `chmod +x start_all.sh && ./start_all.sh`
- **特点**: 适配 Linux/macOS 系统
- **支持**: bash shell

## 如何选择

| 你的情况 | 推荐脚本 |
|---------|---------|
| 首次使用，直接双击启动 | **START_ALL.bat** |
| 首次使用，中文界面 | **START_ALL_CN.bat** |
| 想要灵活控制参数 | **START_ALL.ps1** 或 **START_ALL_CN.ps1** |
| 使用 Linux/macOS | **start_all.sh** |

## PowerShell 权限问题

如果遇到以下错误：
```
"无法加载文件，因为在此系统上禁止执行脚本"
```

解决方案：
```powershell
# 只需运行一次
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

然后重新运行脚本。

## 常见问题

### Q: 如何查看启动日志？
A: 查看 `logs/` 目录下的对应日志文件

### Q: 如何停止服务？
A: 关闭启动脚本的窗口即可自动停止所有服务

### Q: 可以同时启动多个实例吗？
A: 不建议，因为会产生端口冲突。如需要可修改脚本中的端口号。

### Q: 如何只启动后端服务？
A: 使用 PowerShell 脚本并添加参数：
```powershell
.\START_ALL.ps1 -SkipBuild  # 跳过编译，快速启动
```

## 启动脚本流程

```
1. 检查环境（Java/Maven/Node.js）
   ↓
2. 编译项目（mvn clean package）
   ↓
3. 启动后端服务（Backend/Data-Service/Message-Center）
   ↓
4. 启动前端服务（npm run dev）
   ↓
5. 等待用户输入（按 Enter 停止）
   ↓
6. 优雅关闭所有服务
```

## 更多帮助

- 详见 [STARTUP_GUIDE.md](STARTUP_GUIDE.md) - 完整启动指南
- 详见 [QUICK_START.md](QUICK_START.md) - 快速参考
- 详见 [README.md](README.md) - 项目说明

---

**需要帮助？** 查看各脚本顶部的注释或查阅完整指南。
