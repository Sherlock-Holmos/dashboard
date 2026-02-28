# 数据服务（Data Service）

用于数据同步与 ETL 的服务模块，当前为脚手架结构，默认不参与主流程，可按需接入定时任务与数据治理。

## 运行方式
```bash
cd data-service
mvn spring-boot:run
```

## 目录说明
- scripts/python：数据处理脚本
- scripts/sql：数据清洗/初始化脚本

## 说明
该模块当前以骨架为主，功能可按业务需要逐步补齐，与主服务通过接口或消息队列集成。
