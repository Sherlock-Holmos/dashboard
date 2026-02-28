"""整改数据管道 — 采集、清洗整改记录并生成整改分析视图。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..pipeline import Pipeline, PipelineStage, StageType

logger = logging.getLogger("etl.pipeline.rectification")


# ---------------------------------------------------------------------------
# Stage handlers
# ---------------------------------------------------------------------------

def _extract_rectification(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """提取整改记录。"""
    from ...db import engine as default_engine

    query = """
        SELECT
            r.id, r.department_id, r.issue_type, r.status,
            r.due_date, r.completed_date, r.owner,
            r.created_at,
            d.name AS department_name
        FROM rectifications r
        LEFT JOIN departments d ON r.department_id = d.id
        ORDER BY r.created_at DESC
    """

    db_url = config.get("db_url", ctx.params.get("db_url", ""))
    if db_url:
        from ..connectors.database_connector import DatabaseConnector
        connector = DatabaseConnector({"url": db_url})
        connector.connect()
        ctx = connector.extract(ctx, {"query": query, "dataframe_key": "main"})
        connector.close()
    else:
        try:
            df = pd.read_sql(query, default_engine)
        except Exception:
            # Fallback: 不含 JOIN
            fallback_q = "SELECT * FROM rectifications ORDER BY created_at DESC"
            df = pd.read_sql(fallback_q, default_engine)
        ctx.set_dataframe(df, "main")
        ctx.use_dataframe("main")

    logger.info("整改记录提取完成: %d 条", ctx.row_count)
    return ctx


def _clean_rectification(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """清洗整改数据。"""
    from ..transformers.cleaner import DataCleaner

    cleaner = DataCleaner()
    return cleaner.transform(ctx, {
        "operations": [
            {"type": "trim_strings"},
            {"type": "drop_nulls", "columns": ["id"], "how": "any"},
            {"type": "dedup", "columns": ["id"], "keep": "last"},
            {
                "type": "fill_nulls",
                "fills": {
                    "status": "整改中",
                    "owner": "待分配",
                    "issue_type": "其他",
                },
            },
            {
                "type": "cast_types",
                "types": {
                    "due_date": "date",
                    "completed_date": "date",
                    "created_at": "datetime",
                },
            },
            {
                "type": "standardize_text",
                "columns": ["status", "issue_type"],
            },
        ]
    })


def _compute_rectification_metrics(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """计算整改度量指标。"""
    df = ctx.df.copy()
    from datetime import date
    today = date.today()

    # ---- 整改用时 ----
    if "completed_date" in df.columns and "created_at" in df.columns:
        df["rectification_days"] = df.apply(
            lambda r: (r["completed_date"] - r["created_at"].date()).days
            if pd.notna(r.get("completed_date")) and pd.notna(r.get("created_at"))
            else None,
            axis=1,
        )

    # ---- 剩余天数 ----
    if "due_date" in df.columns:
        df["remaining_days"] = df.apply(
            lambda r: (r["due_date"] - today).days
            if pd.notna(r.get("due_date")) and r.get("status") != "已完成"
            else None,
            axis=1,
        )
        df["is_overdue"] = df.apply(
            lambda r: 1 if pd.notna(r.get("remaining_days")) and r["remaining_days"] < 0 else 0,
            axis=1,
        )

    # ---- 风险评分 (0‒100) ----
    df["risk_score"] = 0
    # 超期 +40
    if "is_overdue" in df.columns:
        df.loc[df["is_overdue"] == 1, "risk_score"] += 40
    # 整改中 +20
    df.loc[df["status"] == "整改中", "risk_score"] += 20
    # 未启动 +30
    df.loc[df["status"].isin(["未启动", "未知"]), "risk_score"] += 30
    df["risk_score"] = df["risk_score"].clip(upper=100)

    # ---- ETL 元数据 ----
    df["etl_batch_date"] = today.isoformat()
    df["etl_source"] = "rectification_pipeline"

    ctx.df = df
    return ctx


def _build_department_summary(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """按部门汇总整改指标。"""
    df = ctx.df
    dept_col = "department_name" if "department_name" in df.columns else "department_id"
    if dept_col not in df.columns:
        logger.warning("无部门列，跳过部门汇总")
        return ctx

    agg_dict = {
        "total_count": ("id", "count"),
        "completed": ("status", lambda x: (x == "已完成").sum()),
    }
    if "is_overdue" in df.columns:
        agg_dict["overdue"] = ("is_overdue", "sum")
    if "risk_score" in df.columns:
        agg_dict["avg_risk"] = ("risk_score", "mean")
    if "rectification_days" in df.columns:
        agg_dict["avg_days"] = ("rectification_days", "mean")

    summary = df.groupby(dept_col).agg(**agg_dict).reset_index()
    summary["completion_rate"] = (summary["completed"] / summary["total_count"] * 100).round(2)
    summary.rename(columns={dept_col: "department"}, inplace=True)

    ctx.set_dataframe(summary, "department_summary")
    return ctx


def _validate(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """校验输出数据。"""
    from ..transformers.validator import DataValidator

    return DataValidator().transform(ctx, {
        "rules": [
            {"name": "id_not_null", "column": "id", "check": "not_null", "severity": "error"},
            {"name": "status_valid", "column": "status", "check": "in_set",
             "values": ["整改中", "已完成", "未启动", "未知"], "severity": "warning"},
        ],
        "on_failure": "filter",
    })


# ---------------------------------------------------------------------------
# Pipeline builder
# ---------------------------------------------------------------------------

def build_rectification_pipeline(db_url: str = "") -> Pipeline:
    """
    构建整改数据管道。

    阶段：
    1. 提取整改记录
    2. 数据清洗
    3. 计算整改度量
    4. 数据校验
    5. 部门汇总

    Returns:
        配置好的 Pipeline 实例
    """
    pipeline = Pipeline(
        pipeline_id="rectification_sync",
        name="整改数据管道",
        description="采集整改记录，计算超期、风险评分、完成率等关键指标",
        params={"db_url": db_url},
    )

    pipeline.add_stage(PipelineStage(
        name="extract_rectification",
        stage_type=StageType.EXTRACT,
        handler=_extract_rectification,
        retry_count=2,
        retry_delay_sec=5.0,
    ))

    pipeline.add_stage(PipelineStage(
        name="clean_data",
        stage_type=StageType.TRANSFORM,
        handler=_clean_rectification,
    ))

    pipeline.add_stage(PipelineStage(
        name="compute_metrics",
        stage_type=StageType.TRANSFORM,
        handler=_compute_rectification_metrics,
    ))

    pipeline.add_stage(PipelineStage(
        name="validate_output",
        stage_type=StageType.QUALITY,
        handler=_validate,
    ))

    pipeline.add_stage(PipelineStage(
        name="department_summary",
        stage_type=StageType.TRANSFORM,
        handler=_build_department_summary,
        on_error="log",
    ))

    return pipeline
