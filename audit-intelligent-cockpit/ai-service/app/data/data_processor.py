"""数据处理快捷入口 — 提供 ETL 管道快捷运行方法。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger("data.processor")


def process(data: Any = None, pipeline_id: str | None = None, **kwargs) -> Any:
    """
    处理数据。

    支持两种模式：
    1. 传入 data 进行即席处理（清洗 + 转换）
    2. 指定 pipeline_id 运行预置管道

    Args:
        data: 输入数据（DataFrame / list）
        pipeline_id: 管道 ID（如 'rectification_sync', 'risk_indicator_calc'）
        **kwargs: 额外参数

    Returns:
        处理后的数据
    """
    if pipeline_id:
        return _run_pipeline(pipeline_id, **kwargs)

    if data is None:
        return data

    return _process_inline(data, **kwargs)


def _run_pipeline(pipeline_id: str, **kwargs) -> dict[str, Any]:
    """运行预置管道并返回结果。"""
    from ..routers.etl import get_engine

    engine = get_engine()
    ctx = engine.run(pipeline_id, params=kwargs)
    summary = ctx.summary()

    result: dict[str, Any] = {
        "pipeline_id": pipeline_id,
        "status": summary.get("status"),
        "row_count": ctx.row_count,
        "duration_seconds": summary.get("duration_seconds"),
    }

    # 附带所有命名 DataFrame
    if hasattr(ctx, "_dataframes"):
        for key, df in ctx._dataframes.items():
            if df is not None and not df.empty:
                result[f"data_{key}"] = df.to_dict(orient="records")

    return result


def _process_inline(data: Any, **kwargs) -> Any:
    """即席数据处理。"""
    if isinstance(data, list):
        if not data:
            return data
        df = pd.DataFrame(data)
    elif isinstance(data, pd.DataFrame):
        df = data
    else:
        return data

    from .data_cleaner import clean
    from .data_loader import load

    # 1. 清洗
    clean_ops = kwargs.get("clean_operations")
    df = clean(df, operations=clean_ops)

    # 2. 如有转换配置则执行
    transform_config = kwargs.get("transform")
    if transform_config and isinstance(transform_config, dict):
        from ..etl.context import PipelineContext

        ctx = PipelineContext(pipeline_id="inline_process")
        ctx.df = df

        for op_name, op_config in transform_config.items():
            try:
                from ..etl.registry import ComponentRegistry
                registry = ComponentRegistry()
                transformer = registry.create("transformer", op_name, op_config)
                ctx = transformer.transform(ctx, op_config)
            except Exception as e:
                logger.warning("转换 %s 失败: %s", op_name, e)

        df = ctx.df

    if isinstance(data, list):
        return df.to_dict(orient="records")
    return df


def run_all_pipelines() -> dict[str, Any]:
    """运行所有预置管道。"""
    from ..routers.etl import get_engine

    engine = get_engine()
    ctx_list = engine.run_all()

    output = {}
    for ctx in ctx_list:
        summary = ctx.summary()
        pid = summary.get("pipeline_id", "unknown")
        output[pid] = {
            "status": summary.get("status"),
            "row_count": ctx.row_count,
            "duration_seconds": summary.get("duration_seconds"),
        }

    return output
