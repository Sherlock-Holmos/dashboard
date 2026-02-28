"""部门画像管道 — 多维度构建部门审计画像。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
import numpy as np

from ..context import PipelineContext
from ..pipeline import Pipeline, PipelineStage, StageType

logger = logging.getLogger("etl.pipeline.department_profile")


# ---------------------------------------------------------------------------
# Stage handlers
# ---------------------------------------------------------------------------

def _extract_all_data(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """提取部门画像所需的全部源数据。"""
    from ...db import engine as default_engine

    # 部门基础数据
    try:
        dept_df = pd.read_sql("SELECT id, name, created_at FROM departments", default_engine)
    except Exception:
        dept_df = pd.DataFrame(columns=["id", "name"])
    ctx.set_dataframe(dept_df, "departments")

    # 整改数据
    try:
        rect_df = pd.read_sql("""
            SELECT r.id, r.department_id, d.name AS department_name,
                   r.issue_type, r.status, r.owner,
                   r.due_date, r.completed_date, r.created_at
            FROM rectifications r
            LEFT JOIN departments d ON r.department_id = d.id
        """, default_engine)
    except Exception:
        rect_df = pd.DataFrame()
    ctx.set_dataframe(rect_df, "rectification")

    logger.info("部门画像数据加载: 部门 %d, 整改 %d", len(dept_df), len(rect_df))
    return ctx


def _build_profiles(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """构建每个部门的多维画像。"""
    dept_df = ctx.get_dataframe("departments")
    rect_df = ctx.get_dataframe("rectification")

    from datetime import date
    today = date.today()

    if dept_df.empty:
        ctx.set_dataframe(pd.DataFrame(), "profiles")
        ctx.use_dataframe("profiles")
        return ctx

    # 日期预处理
    for col in ("due_date", "completed_date", "created_at"):
        if col in rect_df.columns:
            rect_df[col] = pd.to_datetime(rect_df[col], errors="coerce").dt.date

    profiles = []
    dept_col = "department_name" if "department_name" in rect_df.columns else None

    for _, dept in dept_df.iterrows():
        dept_name = dept.get("name", "")
        if dept_col:
            dept_rect = rect_df[rect_df[dept_col] == dept_name]
        else:
            dept_rect = pd.DataFrame()

        profile = _compute_single_profile(dept_name, dept, dept_rect, today)
        profiles.append(profile)

    profile_df = pd.DataFrame(profiles)
    ctx.set_dataframe(profile_df, "profiles")
    ctx.use_dataframe("profiles")

    logger.info("部门画像构建完成: %d 个部门", len(profile_df))
    return ctx


def _compute_single_profile(
    dept_name: str,
    dept_info: pd.Series,
    rect_df: pd.DataFrame,
    today,
) -> dict:
    """为单个部门计算画像指标。"""
    total = len(rect_df)

    if total == 0:
        return {
            "department": dept_name,
            "total_issues": 0,
            "completion_rate": 100.0,
            "overdue_rate": 0.0,
            "avg_rectification_days": None,
            "top_problem_type": None,
            "issue_type_distribution": "{}",
            "status_distribution": "{}",
            "monthly_trend": "[]",
            "risk_score": 0,
            "health_grade": "A",
            "profile_tags": "无问题记录",
            "calculated_at": today.isoformat(),
        }

    completed = (rect_df["status"] == "已完成").sum()
    pending = total - completed
    completion_rate = round(completed / total * 100, 2)

    # 超期统计
    overdue = 0
    if "due_date" in rect_df.columns:
        overdue = rect_df.apply(
            lambda r: 1 if pd.notna(r.get("due_date"))
                      and r["due_date"] < today
                      and r.get("status") not in ("已完成", "已验收")
            else 0, axis=1
        ).sum()
    overdue_rate = round(overdue / total * 100, 2)

    # 平均整改周期
    avg_days = None
    if "completed_date" in rect_df.columns and "created_at" in rect_df.columns:
        done = rect_df[rect_df["status"] == "已完成"]
        if not done.empty:
            days = done.apply(
                lambda r: (r["completed_date"] - r["created_at"]).days
                if pd.notna(r.get("completed_date")) and pd.notna(r.get("created_at"))
                else None, axis=1
            ).dropna()
            avg_days = round(days.mean(), 1) if not days.empty else None

    # 问题类型 Top 1
    top_problem = None
    if "issue_type" in rect_df.columns:
        vc = rect_df["issue_type"].value_counts()
        top_problem = vc.index[0] if not vc.empty else None

    # 问题类型分布（替代原严重程度分布）
    issue_type_dist = "{}"
    if "issue_type" in rect_df.columns:
        issue_type_dist = rect_df["issue_type"].value_counts().to_dict()

    # 状态分布
    status_dist = rect_df["status"].value_counts().to_dict() if "status" in rect_df.columns else {}

    # 月度趋势（最近 6 个月）
    monthly_trend = []
    if "created_at" in rect_df.columns:
        rect_df_copy = rect_df.copy()
        rect_df_copy["created_at"] = pd.to_datetime(rect_df_copy["created_at"], errors="coerce")
        rect_df_copy["month"] = rect_df_copy["created_at"].dt.to_period("M").astype(str)
        trend = rect_df_copy.groupby("month").size().tail(6).to_dict()
        monthly_trend = [{"month": k, "count": int(v)} for k, v in trend.items()]

    # 风险评分（无严重程度字段，调整权重）
    risk_score = int(min(round(
        max(0, 100 - completion_rate) * 0.40
        + min(overdue_rate, 100) * 0.35
        + (pending / total * 100 if total > 0 else 0) * 0.25
    ), 100))

    health_grade = _grade(risk_score)

    # 画像标签
    tags = _generate_tags(completion_rate, overdue_rate, avg_days, total, risk_score)

    import json
    return {
        "department": dept_name,
        "total_issues": int(total),
        "completion_rate": completion_rate,
        "overdue_rate": overdue_rate,
        "avg_rectification_days": avg_days,
        "top_problem_type": top_problem,
        "issue_type_distribution": json.dumps(issue_type_dist, ensure_ascii=False),
        "status_distribution": json.dumps(status_dist, ensure_ascii=False),
        "monthly_trend": json.dumps(monthly_trend, ensure_ascii=False),
        "risk_score": risk_score,
        "health_grade": health_grade,
        "profile_tags": ", ".join(tags) if tags else "正常",
        "calculated_at": today.isoformat(),
    }


def _grade(score: int) -> str:
    if score <= 15:
        return "A"
    elif score <= 30:
        return "B"
    elif score <= 50:
        return "C"
    elif score <= 75:
        return "D"
    else:
        return "E"


def _generate_tags(
    completion_rate: float,
    overdue_rate: float,
    avg_days: float | None,
    total: int,
    risk_score: int,
) -> list[str]:
    """根据指标自动生成画像标签。"""
    tags = []

    if completion_rate >= 90:
        tags.append("高效整改")
    elif completion_rate < 50:
        tags.append("整改滞后")

    if overdue_rate >= 30:
        tags.append("超期严重")
    elif overdue_rate == 0:
        tags.append("无超期")

    if avg_days is not None:
        if avg_days <= 7:
            tags.append("快速响应")
        elif avg_days >= 30:
            tags.append("整改周期长")

    if total >= 20:
        tags.append("问题集中")
    elif total <= 3:
        tags.append("问题较少")

    if risk_score >= 60:
        tags.append("重点关注")

    return tags


def _quality_report(ctx: PipelineContext, config: dict[str, Any]) -> PipelineContext:
    """输出质量摘要。"""
    from ..quality.checker import DataQualityChecker

    checker = DataQualityChecker()
    return checker.check(ctx, {
        "dimensions": ["completeness", "uniqueness"],
    })


# ---------------------------------------------------------------------------
# Pipeline builder
# ---------------------------------------------------------------------------

def build_department_profile_pipeline(db_url: str = "") -> Pipeline:
    """
    构建部门画像管道。

    阶段：
    1. 提取全部源数据
    2. 构建部门画像
    3. 质量检查

    Returns:
        配置好的 Pipeline 实例
    """
    pipeline = Pipeline(
        pipeline_id="department_profile",
        name="部门画像管道",
        description="多维度构建部门审计画像，含完成率、超期率、风险评分、标签等",
        params={"db_url": db_url},
    )

    pipeline.add_stage(PipelineStage(
        name="extract_all",
        stage_type=StageType.EXTRACT,
        handler=_extract_all_data,
        retry_count=2,
    ))

    pipeline.add_stage(PipelineStage(
        name="build_profiles",
        stage_type=StageType.TRANSFORM,
        handler=_build_profiles,
    ))

    pipeline.add_stage(PipelineStage(
        name="quality_report",
        stage_type=StageType.QUALITY,
        handler=_quality_report,
        on_error="log",
    ))

    return pipeline
