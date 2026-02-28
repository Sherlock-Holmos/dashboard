"""数据清洗快捷入口 — 委派到 ETL 清洗组件。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger("data.cleaner")


def clean(data: Any, operations: list[dict] | None = None) -> Any:
    """
    清洗数据。

    Args:
        data: 输入数据（DataFrame / list[dict] / dict）
        operations: 清洗操作列表，参见 etl.transformers.cleaner

    Returns:
        清洗后的数据（与输入类型一致）
    """
    if data is None:
        return data

    # 转为 DataFrame
    if isinstance(data, pd.DataFrame):
        df = data
        is_df = True
    elif isinstance(data, list):
        if not data:
            return data
        df = pd.DataFrame(data)
        is_df = False
    elif isinstance(data, dict):
        df = pd.DataFrame([data])
        is_df = False
    else:
        return data

    if operations is None:
        # 默认清洗操作
        operations = [
            {"type": "trim_strings"},
            {"type": "drop_nulls", "how": "all"},
            {"type": "dedup"},
        ]

    from ..etl.transformers.cleaner import DataCleaner
    from ..etl.context import PipelineContext

    ctx = PipelineContext(pipeline_id="inline_clean")
    ctx.df = df

    cleaner = DataCleaner()
    ctx = cleaner.transform(ctx, {"operations": operations})

    result_df = ctx.df
    logger.info("数据清洗完成: %d → %d 行", len(df), len(result_df))

    if is_df:
        return result_df
    return result_df.to_dict(orient="records")
