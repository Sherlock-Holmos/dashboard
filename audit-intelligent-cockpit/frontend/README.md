# 审计整改智能驾驶舱 - 前端

毕业设计：基于多源数据融合的审计整改智能驾驶舱系统（前端部分）。

## 功能概览
- 多维度仪表盘：整改率、超期数、部门排名
- AI 智能分析：整改完成率预测、薄弱环节识别
- 钻取分析：点击图表查看明细
- 预警阈值设置与实时同步
- AI 生成周期性分析报告

## 技术栈
- Vue 3 + Vite
- Element Plus
- ECharts
- MSW（Mock Service Worker）

## 本地运行
```bash
npm install
npm run dev
```
默认代理后端地址为 `http://localhost:8080`，见 [frontend/vite.config.js](frontend/vite.config.js)。

默认账号：`admin` / `admin123`（需后端已初始化数据库）。

## 前端单独测试（Mock 模式）
无需启动后端，使用内置 Mock 接口即可联调与演示。

```bash
npm install
npm run dev:mock
```

默认账号：`admin` / `admin123`。

## Mock 账号与场景
Mock 支持多账号权限与多场景切换（右上角下拉）。

账号示例：
- `admin` / `admin123`（管理员）
- `analyst` / 任意（分析师，仅智能分析）
- `operator` / 任意（预警专员，仅预警中心）
- `viewer` / 任意（访客，仅总览驾驶舱）

场景示例：常规运营 / 高压超期 / 修复回暖。

## 环境变量
- `VITE_USE_MOCK`：true/false，启用 Mock
- `VITE_API_BASE_URL`：API 基础地址，默认空字符串

## 登录与鉴权
- 前端会自动携带本地 `accessToken` 作为 `Authorization` 请求头。
- 若后端未开启 `SECURITY_OPEN`，请先完成登录获取 token。

## 构建与预览
```bash
npm run build
npm run preview
```

## 验收要点对齐
- 数据实时同步（模拟 5 秒刷新）
- AI 预测误差 ≤ 10%（模拟策略）
- 图表交互流畅（点击钻取）
- 预警及时准确（阈值设置）
