# 数据库（Database）

包含表结构、迁移脚本与初始化 SQL。

## 目录说明
- migration：版本化迁移脚本（V1/V2/V3）
- schema：ER 图与表结构说明
- sql：初始化与种子数据脚本

## 初始化示例
```bash
# 按顺序执行
database/sql/01-init-database.sql
database/sql/02-create-tables.sql
database/sql/03-init-data.sql
database/sql/04-indexes-constraints.sql
```

默认初始化账号：`admin` / `admin123`。

建议使用 UTF-8 连接执行脚本（避免中文乱码）：
```sql
SET NAMES utf8mb4;
```

## 迁移说明
迁移脚本位于 [database/migration](database/migration)，可配合 Flyway/Liquibase 使用。
