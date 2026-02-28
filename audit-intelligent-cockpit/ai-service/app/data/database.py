"""数据库工具 — 封装 ETL 常用的数据库操作。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

logger = logging.getLogger("data.database")


def get_db():
    """获取 SQLAlchemy Session（兼容旧调用方式）。"""
    from ..db import SessionLocal
    return SessionLocal()


def get_engine():
    """获取 SQLAlchemy Engine。"""
    from ..db import engine
    return engine


def read_table(table_name: str, where: str | None = None, limit: int | None = None) -> pd.DataFrame:
    """
    从数据库读取完整表或带条件查询。

    Args:
        table_name: 表名
        where: 可选 WHERE 条件（不含 WHERE 关键字）
        limit: 行数限制

    Returns:
        pandas DataFrame
    """
    engine = get_engine()
    query = f"SELECT * FROM {table_name}"
    if where:
        query += f" WHERE {where}"
    if limit:
        query += f" LIMIT {limit}"
    try:
        return pd.read_sql(query, engine)
    except Exception as e:
        logger.error("读取表 %s 失败: %s", table_name, e)
        return pd.DataFrame()


def write_dataframe(
    df: pd.DataFrame,
    table_name: str,
    if_exists: str = "append",
    index: bool = False,
) -> int:
    """
    将 DataFrame 写入数据库。

    Args:
        df: 数据
        table_name: 目标表名
        if_exists: 'append' | 'replace' | 'fail'
        index: 是否写入索引列

    Returns:
        写入行数
    """
    engine = get_engine()
    try:
        rows = df.to_sql(table_name, engine, if_exists=if_exists, index=index)
        logger.info("写入表 %s: %d 行", table_name, rows or len(df))
        return rows or len(df)
    except Exception as e:
        logger.error("写入表 %s 失败: %s", table_name, e)
        raise


def execute_sql(sql: str, params: dict[str, Any] | None = None) -> list[dict]:
    """
    执行任意 SQL（适用于 DDL / DML / 查询）。

    Returns:
        查询结果列表（若为 DML 则返回空列表）
    """
    from sqlalchemy import text
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        if result.returns_rows:
            return [dict(row._mapping) for row in result]
        conn.commit()
        return []
