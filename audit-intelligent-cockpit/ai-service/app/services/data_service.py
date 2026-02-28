"""数据服务 — 业务层数据访问和处理接口。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger("services.data")


def load_data(
    source: str | None = None,
    source_type: str = "auto",
    **kwargs,
) -> list[dict]:
    """
    加载数据（兼容旧接口 + ETL 增强）。

    Args:
        source: 数据源标识
        source_type: 来源类型
        **kwargs: 附加参数

    Returns:
        数据记录列表
    """
    from ..data.data_loader import load

    result = load(source=source, source_type=source_type, **kwargs)

    if isinstance(result, pd.DataFrame):
        return result.to_dict(orient="records")
    if isinstance(result, list):
        return result
    return []


def get_rectification_data(
    department: str | None = None,
    status: str | None = None,
    limit: int | None = None,
) -> list[dict]:
    """获取整改数据（带过滤）。"""
    from ..data.database import read_table

    conditions = []
    if department:
        conditions.append(f"responsible_department = '{department}'")
    if status:
        conditions.append(f"status = '{status}'")

    where = " AND ".join(conditions) if conditions else None
    df = read_table("rectification", where=where, limit=limit)

    return df.to_dict(orient="records") if not df.empty else []


def get_department_stats() -> list[dict]:
    """获取部门级统计（委托给 ETL 部门画像管道）。"""
    try:
        from ..data.data_processor import process
        result = process(pipeline_id="department_profile")
        return result.get("data_profiles", [])
    except Exception as e:
        logger.warning("部门统计生成失败，返回空: %s", e)
        return []


def get_risk_indicators() -> dict[str, Any]:
    """获取风险指标（委托给 ETL 风险管道）。"""
    try:
        from ..data.data_processor import process
        result = process(pipeline_id="risk_indicator_calc")
        return {
            "indicators": result.get("data_risk_indicators", []),
            "warnings": result.get("data_warnings", []),
            "trend": result.get("data_risk_trend", []),
        }
    except Exception as e:
        logger.warning("风险指标生成失败: %s", e)
        return {"indicators": [], "warnings": [], "trend": []}


def run_etl_sync() -> dict[str, Any]:
    """执行全量 ETL 同步。"""
    from ..data.data_processor import run_all_pipelines
    return run_all_pipelines()
