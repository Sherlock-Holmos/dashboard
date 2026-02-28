"""管道注册与初始化 — 将预置管道注册到 ETL 引擎。"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..engine import ETLEngine

logger = logging.getLogger("etl.pipelines.setup")


def register_all_pipelines(engine: "ETLEngine", db_url: str = "") -> None:
    """
    将所有预置业务管道注册到 ETL 引擎。

    Args:
        engine: ETL 引擎实例
        db_url: 可选数据库连接 URL（传透给各管道）
    """
    from .audit_data_pipeline import build_audit_data_pipeline
    from .rectification_pipeline import build_rectification_pipeline
    from .risk_indicator_pipeline import build_risk_indicator_pipeline
    from .department_profile_pipeline import build_department_profile_pipeline

    pipelines = [
        build_audit_data_pipeline(db_url),
        build_rectification_pipeline(db_url),
        build_risk_indicator_pipeline(db_url),
        build_department_profile_pipeline(db_url),
    ]

    for pipeline in pipelines:
        engine.register_pipeline(pipeline)
        logger.info("已注册管道: %s (%s)", pipeline.name, pipeline.pipeline_id)

    logger.info("全部 %d 条预置管道注册完毕", len(pipelines))
