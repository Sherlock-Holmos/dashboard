# 观测监控（Monitor）

Prometheus + Grafana + Alertmanager 观测栈配置。

## 启动方式
```bash
cd monitor
docker compose up -d
```

## 说明
当前为基础配置模板，端口与数据源需按实际部署补充完善。
如需接入后端指标，请在后端暴露监控端点并在 Prometheus 配置中添加抓取目标。
