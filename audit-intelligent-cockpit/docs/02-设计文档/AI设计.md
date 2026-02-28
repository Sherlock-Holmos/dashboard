# AI 设计

## 目标
- 预测整改完成率与风险趋势
- 输出可解释的分析建议

## 数据来源
- 整改记录与历史趋势
- 预警数据与部门画像

## 服务设计
- FastAPI 提供预测与报告接口
- SQLite/数据库存储模型与指标

接口示例：
- `GET /api/dashboard/overview`
- `GET /api/dashboard/report`

## 输出指标
- 预测整改率
- 风险评分
- 预测误差与报告摘要
