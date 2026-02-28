"""风险指标管道 — 基于整改与审计数据计算风险评分和预警指标。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
import numpy as np

from ..context import PipelineContext
from ..pipeline import Pipeline, PipelineStage, StageType

logger = logging.getLogger("etl.pipeline.risk_indicator")


# ---------------------------------------------------------------------------
# Stage handlers
# ---------------------------------------------------------------------------

def _extract_source_data(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """同时加载整改数据和审计数据作为风险计算输入。"""
    from ...db import engine as default_engine

    # 整改数据
    rectification_q = """
        SELECT r.id, r.issue_type, r.status,
               r.department_id, r.due_date, r.completed_date,
               r.owner, r.created_at,
               d.name AS department_name
        FROM rectifications r
        LEFT JOIN departments d ON r.department_id = d.id
    """
    try:
        rect_df = pd.read_sql(rectification_q, default_engine)
    except Exception:
        # Fallback
        try:
            rect_df = pd.read_sql("SELECT * FROM rectifications", default_engine)
        except Exception:
            rect_df = pd.DataFrame()
    ctx.set_dataframe(rect_df, "rectification")

    # 部门数据
    dept_q = "SELECT id, name FROM departments"
    try:
        dept_df = pd.read_sql(dept_q, default_engine)
    except Exception:
        dept_df = pd.DataFrame(columns=["id", "name"])
    ctx.set_dataframe(dept_df, "departments")

    # 主 DataFrame 设为整改数据
    if not rect_df.empty:
        ctx.use_dataframe("rectification")
    logger.info("风险指标数据源加载: 整改 %d 条, 部门 %d 个", len(rect_df), len(dept_df))
    return ctx


def _compute_department_risk(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """计算部门级风险指标。"""
    rect_df = ctx.get_dataframe("rectification")
    dept_df = ctx.get_dataframe("departments")

    if rect_df.empty:
        ctx.set_dataframe(pd.DataFrame(), "risk_indicators")
        return ctx

    from datetime import date
    today = date.today()

    # 转换日期
    for col in ("due_date", "completed_date", "created_at"):
        if col in rect_df.columns:
            rect_df[col] = pd.to_datetime(rect_df[col], errors="coerce").dt.date

    dept_col = "department_name"
    if dept_col not in rect_df.columns:
        dept_col = "department_id"

    if not dept_col:
        logger.warning("未找到部门列，跳过部门风险计算")
        ctx.set_dataframe(pd.DataFrame(), "risk_indicators")
        return ctx

    # 逐部门计算
    risk_records = []
    for dept_name, group in rect_df.groupby(dept_col):
        total = len(group)
        completed = (group["status"] == "已完成").sum()
        in_progress = (group["status"] == "整改中").sum()
        pending = total - completed - in_progress

        # 超期数
        overdue = 0
        if "due_date" in group.columns:
            overdue = group.apply(
                lambda r: 1 if pd.notna(r.get("due_date"))
                          and r["due_date"] < today
                          and r.get("status") != "已完成"
                else 0, axis=1
            ).sum()

        completion_rate = round(completed / total * 100, 2) if total > 0 else 0.0
        overdue_rate = round(overdue / total * 100, 2) if total > 0 else 0.0

        # 平均整改周期
        avg_cycle = None
        if "completed_date" in group.columns and "created_at" in group.columns:
            done = group[group["status"] == "已完成"]
            if not done.empty:
                days = done.apply(
                    lambda r: (r["completed_date"] - r["created_at"]).days
                    if pd.notna(r.get("completed_date")) and pd.notna(r.get("created_at"))
                    else None,
                    axis=1,
                ).dropna()
                avg_cycle = round(days.mean(), 1) if not days.empty else None

        # 综合风险评分 (0‒100)
        risk_score = _calculate_risk_score(
            completion_rate=completion_rate,
            overdue_rate=overdue_rate,
            pending_count=pending,
            total=total,
        )

        risk_level = _classify_risk(risk_score)

        risk_records.append({
            "department": dept_name,
            "total_issues": int(total),
            "completed": int(completed),
            "in_progress": int(in_progress),
            "pending": int(pending),
            "overdue": int(overdue),
            "completion_rate": completion_rate,
            "overdue_rate": overdue_rate,
            "avg_rectification_days": avg_cycle,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "calculated_at": today.isoformat(),
        })

    risk_df = pd.DataFrame(risk_records)
    ctx.set_dataframe(risk_df, "risk_indicators")
    ctx.use_dataframe("risk_indicators")

    logger.info("部门风险指标计算完成: %d 个部门", len(risk_df))
    return ctx


def _calculate_risk_score(
    completion_rate: float,
    overdue_rate: float,
    pending_count: int,
    total: int,
) -> int:
    """
    综合风险评分算法 (0‒100):
        - 完成率权重 40%  (低完成率 → 高分)
        - 超期率权重 35%
        - 待处理占比权重 25%
    """
    # 完成率得分：完成率越低风险越高
    score_completion = max(0, 100 - completion_rate) * 0.40

    # 超期率得分
    score_overdue = min(overdue_rate, 100) * 0.35

    # 待处理占比得分
    pending_rate = (pending_count / total * 100) if total > 0 else 0
    score_pending = min(pending_rate, 100) * 0.25

    total_score = score_completion + score_overdue + score_pending
    return int(min(round(total_score), 100))


def _classify_risk(score: int) -> str:
    """风险等级分类。"""
    if score >= 75:
        return "高风险"
    elif score >= 50:
        return "中高风险"
    elif score >= 30:
        return "中风险"
    elif score >= 15:
        return "低风险"
    else:
        return "安全"


def _compute_trend(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """计算风险趋势（按月汇总问题数）。"""
    rect_df = ctx.get_dataframe("rectification")
    if rect_df.empty or "created_at" not in rect_df.columns:
        ctx.set_dataframe(pd.DataFrame(), "risk_trend")
        return ctx

    rect_df["created_at"] = pd.to_datetime(rect_df["created_at"], errors="coerce")
    rect_df["month"] = rect_df["created_at"].dt.to_period("M").astype(str)

    trend = rect_df.groupby("month").agg(
        new_issues=("id", "count"),
    ).reset_index().sort_values("month")

    # 添加已完成数量
    if "status" in rect_df.columns:
        completed_trend = rect_df[rect_df["status"] == "已完成"].groupby("month").size().rename("completed_count")
        trend = trend.merge(completed_trend, on="month", how="left").fillna(0)

    ctx.set_dataframe(trend, "risk_trend")
    logger.info("风险趋势计算完成: %d 个月份", len(trend))
    return ctx


def _generate_warnings(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """基于风险指标生成预警记录。"""
    risk_df = ctx.get_dataframe("risk_indicators")
    if risk_df.empty:
        ctx.set_dataframe(pd.DataFrame(), "warnings")
        return ctx

    from datetime import datetime

    warnings = []
    for _, row in risk_df.iterrows():
        if row["risk_score"] >= 60:
            warnings.append({
                "department": row["department"],
                "warning_type": "高风险预警",
                "level": "严重" if row["risk_score"] >= 75 else "重要",
                "message": (
                    f"{row['department']}风险评分 {row['risk_score']}，"
                    f"完成率 {row['completion_rate']}%，超期率 {row['overdue_rate']}%"
                ),
                "metric_value": row["risk_score"],
                "created_at": datetime.now().isoformat(),
            })

        if row["overdue_rate"] >= 30:
            warnings.append({
                "department": row["department"],
                "warning_type": "超期预警",
                "level": "重要",
                "message": f"{row['department']}超期率 {row['overdue_rate']}%，超期 {row['overdue']} 项",
                "metric_value": row["overdue_rate"],
                "created_at": datetime.now().isoformat(),
            })

    ctx.set_dataframe(pd.DataFrame(warnings) if warnings else pd.DataFrame(), "warnings")
    logger.info("预警生成完成: %d 条", len(warnings))
    return ctx


# ---------------------------------------------------------------------------
# Pipeline builder
# ---------------------------------------------------------------------------

def build_risk_indicator_pipeline(db_url: str = "") -> Pipeline:
    """
    构建风险指标计算管道。

    阶段：
    1. 加载源数据（整改+部门）
    2. 计算部门风险指标
    3. 计算风险趋势
    4. 生成预警记录

    Returns:
        配置好的 Pipeline 实例
    """
    pipeline = Pipeline(
        pipeline_id="risk_indicator_calc",
        name="风险指标计算管道",
        description="基于整改数据计算部门级风险评分、趋势分析和预警生成",
        params={"db_url": db_url},
    )

    pipeline.add_stage(PipelineStage(
        name="extract_source",
        stage_type=StageType.EXTRACT,
        handler=_extract_source_data,
        retry_count=2,
    ))

    pipeline.add_stage(PipelineStage(
        name="compute_dept_risk",
        stage_type=StageType.TRANSFORM,
        handler=_compute_department_risk,
    ))

    pipeline.add_stage(PipelineStage(
        name="compute_trend",
        stage_type=StageType.TRANSFORM,
        handler=_compute_trend,
        on_error="log",
    ))

    pipeline.add_stage(PipelineStage(
        name="generate_warnings",
        stage_type=StageType.TRANSFORM,
        handler=_generate_warnings,
        on_error="log",
    ))

    return pipeline
