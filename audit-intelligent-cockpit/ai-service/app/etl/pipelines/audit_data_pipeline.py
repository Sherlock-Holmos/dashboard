"""审计数据同步管道 — 从多源采集审计数据并融合入仓。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..pipeline import Pipeline, PipelineStage, StageType

logger = logging.getLogger("etl.pipeline.audit_data")


def _extract_from_db(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """从业务数据库提取审计数据。"""
    from ..connectors.database_connector import DatabaseConnector

    db_url = config.get("db_url", ctx.params.get("db_url", ""))
    query = config.get("query", """
        SELECT
            r.id, r.department_id, r.issue_type, r.status,
            r.due_date, r.completed_date, r.owner, r.created_at,
            d.name as department_name
        FROM rectifications r
        LEFT JOIN departments d ON r.department_id = d.id
        ORDER BY r.created_at DESC
    """)

    if db_url:
        connector = DatabaseConnector({"url": db_url})
        connector.connect()
        ctx = connector.extract(ctx, {"query": query, "dataframe_key": "main"})
        connector.close()
    else:
        # Fallback: 从 SQLAlchemy session 直接加载（SQLite 场景）
        from ...db import engine as default_engine
        df = pd.read_sql(query, default_engine)
        ctx.set_dataframe(df, "main")
        ctx.use_dataframe("main")
        ctx.add_lineage(source="local_db", target="main", columns=list(df.columns))

    logger.info("审计数据提取: %d 条", ctx.row_count)
    return ctx


def _extract_departments(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """提取部门维度数据。"""
    from ...db import engine as default_engine

    query = "SELECT id, name, created_at FROM departments"
    db_url = config.get("db_url", ctx.params.get("db_url", ""))

    if db_url:
        from ..connectors.database_connector import DatabaseConnector
        connector = DatabaseConnector({"url": db_url})
        connector.connect()
        ctx = connector.extract(ctx, {"query": query, "dataframe_key": "departments"})
        connector.close()
    else:
        df = pd.read_sql(query, default_engine)
        ctx.set_dataframe(df, "departments")

    return ctx


def _clean_audit_data(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """清洗审计数据。"""
    from ..transformers.cleaner import DataCleaner

    cleaner = DataCleaner()
    return cleaner.transform(ctx, {
        "operations": [
            {"type": "trim_strings"},
            {"type": "drop_nulls", "columns": ["id", "department_id", "issue_type"], "how": "any"},
            {"type": "dedup", "columns": ["id"], "keep": "last"},
            {
                "type": "fill_nulls",
                "fills": {"status": "未知", "owner": "待指定"},
            },
            {
                "type": "cast_types",
                "types": {
                    "id": "int64",
                    "department_id": "int64",
                    "created_at": "datetime",
                    "due_date": "date",
                    "completed_date": "date",
                },
            },
            {
                "type": "filter_rows",
                "conditions": [
                    {"column": "status", "op": "in", "value": ["整改中", "已完成", "未启动", "未知"]},
                ],
            },
        ]
    })


def _enrich_audit_data(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """富化审计数据 — 添加衍生字段。"""
    from ..transformers.enricher import DataEnricher

    enricher = DataEnricher()
    return enricher.transform(ctx, {
        "operations": [
            {
                "type": "lookup",
                "column": "status",
                "mapping": {
                    "整改中": {"label": "进行中", "priority": 2, "code": "RECTIFYING"},
                    "已完成": {"label": "已完成", "priority": 0, "code": "DONE"},
                    "未启动": {"label": "待处理", "priority": 3, "code": "PENDING"},
                    "未知": {"label": "未知", "priority": 1, "code": "UNKNOWN"},
                },
                "target_columns": ["status_label", "status_priority", "status_code"],
            },
            {
                "type": "date_features",
                "column": "created_at",
                "features": ["year", "month", "quarter", "weekday"],
                "prefix": "created",
            },
        ]
    })


def _add_computed_fields(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """添加计算字段。"""
    df = ctx.df.copy()
    from datetime import date
    today = date.today()

    # 超期天数
    if "due_date" in df.columns:
        df["overdue_days"] = df.apply(
            lambda row: max(0, (today - row["due_date"]).days) if row.get("status") != "已完成" and pd.notna(row.get("due_date")) else 0,
            axis=1,
        )

    # 是否超期
    df["is_overdue"] = (df.get("overdue_days", pd.Series(0)) > 0).astype(int)

    # 整改用时（天）
    if "completed_date" in df.columns and "created_at" in df.columns:
        df["rectification_days"] = df.apply(
            lambda row: (row["completed_date"] - row["created_at"].date()).days
            if pd.notna(row.get("completed_date")) and pd.notna(row.get("created_at"))
            else None,
            axis=1,
        )

    # 数据批次标记
    df["etl_batch_date"] = today.isoformat()
    df["etl_source"] = "audit_data_pipeline"

    ctx.df = df
    return ctx


def _validate_output(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """校验输出数据质量。"""
    from ..transformers.validator import DataValidator

    validator = DataValidator()
    return validator.transform(ctx, {
        "rules": [
            {"name": "id_not_null", "column": "id", "check": "not_null", "severity": "error"},
            {"name": "dept_not_null", "column": "department_id", "check": "not_null", "severity": "error"},
            {"name": "status_valid", "column": "status", "check": "in_set",
             "values": ["整改中", "已完成", "未启动", "未知"], "severity": "warning"},
        ],
        "on_failure": "filter",
    })


def _quality_check(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """数据质量检查。"""
    from ..quality.checker import DataQualityChecker

    checker = DataQualityChecker()
    return checker.check(ctx, {
        "dimensions": ["completeness", "uniqueness", "consistency"],
        "column_rules": {
            "status": {"valid_values": ["整改中", "已完成", "未启动", "未知"]},
        },
    })


def build_audit_data_pipeline(db_url: str = "") -> Pipeline:
    """
    构建审计数据同步管道。

    阶段：
    1. 提取审计数据（数据库）
    2. 提取部门维度
    3. 数据清洗
    4. 数据富化
    5. 计算字段
    6. 数据校验
    7. 质量检查

    Args:
        db_url: 可选的数据库连接 URL

    Returns:
        配置好的 Pipeline 实例
    """
    pipeline = Pipeline(
        pipeline_id="audit_data_sync",
        name="审计数据同步管道",
        description="从业务数据库提取审计整改数据，经过清洗、富化后加工为分析就绪数据",
        params={"db_url": db_url},
    )

    pipeline.add_stage(PipelineStage(
        name="extract_audit_data",
        stage_type=StageType.EXTRACT,
        handler=_extract_from_db,
        retry_count=2,
        retry_delay_sec=5.0,
    ))

    pipeline.add_stage(PipelineStage(
        name="extract_departments",
        stage_type=StageType.EXTRACT,
        handler=_extract_departments,
        on_error="log",  # 部门数据失败不影响主流程
    ))

    pipeline.add_stage(PipelineStage(
        name="clean_data",
        stage_type=StageType.TRANSFORM,
        handler=_clean_audit_data,
    ))

    pipeline.add_stage(PipelineStage(
        name="enrich_data",
        stage_type=StageType.TRANSFORM,
        handler=_enrich_audit_data,
    ))

    pipeline.add_stage(PipelineStage(
        name="compute_fields",
        stage_type=StageType.TRANSFORM,
        handler=_add_computed_fields,
    ))

    pipeline.add_stage(PipelineStage(
        name="validate_output",
        stage_type=StageType.QUALITY,
        handler=_validate_output,
    ))

    pipeline.add_stage(PipelineStage(
        name="quality_check",
        stage_type=StageType.QUALITY,
        handler=_quality_check,
        on_error="log",  # 质量检查失败不阻塞管道
    ))

    return pipeline
