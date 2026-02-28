"""数据加载快捷入口 — 从多源加载数据。"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger("data.loader")


def load(
    source: str | None = None,
    source_type: str = "auto",
    **kwargs: Any,
) -> list[dict] | pd.DataFrame:
    """
    从各种来源加载数据。

    Args:
        source: 数据源标识（表名 / 文件路径 / URL）
        source_type: 'database' | 'file' | 'api' | 'auto'
        **kwargs: 传递给底层连接器的参数

    Returns:
        加载的数据
    """
    if source is None:
        return _load_default_rectification()

    if source_type == "auto":
        source_type = _detect_type(source)

    if source_type == "database":
        return _load_from_database(source, **kwargs)
    elif source_type == "file":
        return _load_from_file(source, **kwargs)
    elif source_type == "api":
        return _load_from_api(source, **kwargs)
    else:
        logger.warning("未知数据源类型: %s", source_type)
        return []


def _detect_type(source: str) -> str:
    if source.startswith(("http://", "https://")):
        return "api"
    if Path(source).suffix in (".csv", ".json", ".xlsx", ".xls", ".parquet"):
        return "file"
    return "database"


def _load_default_rectification() -> list[dict]:
    """默认加载整改数据。"""
    from .database import read_table
    df = read_table("rectification")
    if df.empty:
        logger.info("整改数据为空，尝试从 seed 数据加载")
        return []
    return df.to_dict(orient="records")


def _load_from_database(table_or_query: str, **kwargs) -> pd.DataFrame:
    """从数据库加载。"""
    from ..etl.connectors.database_connector import DatabaseConnector
    from ..etl.context import PipelineContext

    db_url = kwargs.pop("db_url", None)
    if db_url is None:
        from ..config import settings
        db_url = settings.database_url

    connector = DatabaseConnector({"url": db_url})
    connector.connect()

    ctx = PipelineContext(pipeline_id="inline_load")
    extract_config = {"dataframe_key": "main"}

    # 判断是表名还是 SQL
    if table_or_query.strip().upper().startswith("SELECT"):
        extract_config["query"] = table_or_query
    else:
        extract_config["query"] = f"SELECT * FROM {table_or_query}"

    if "limit" in kwargs:
        extract_config["query"] += f" LIMIT {kwargs['limit']}"

    ctx = connector.extract(ctx, extract_config)
    connector.close()

    return ctx.df


def _load_from_file(filepath: str, **kwargs) -> pd.DataFrame:
    """从文件加载。"""
    from ..etl.connectors.file_connector import FileConnector
    from ..etl.context import PipelineContext

    connector = FileConnector({"path": filepath, **kwargs})
    connector.connect()

    ctx = PipelineContext(pipeline_id="inline_load")
    ctx = connector.extract(ctx, {"dataframe_key": "main"})
    connector.close()

    return ctx.df


def _load_from_api(url: str, **kwargs) -> pd.DataFrame:
    """从 API 加载。"""
    from ..etl.connectors.api_connector import APIConnector
    from ..etl.context import PipelineContext

    connector = APIConnector({"base_url": url, **kwargs})
    connector.connect()

    ctx = PipelineContext(pipeline_id="inline_load")
    ctx = connector.extract(ctx, {"dataframe_key": "main"})
    connector.close()

    return ctx.df
