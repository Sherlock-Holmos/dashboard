"""数据库连接器 — 支持 MySQL、PostgreSQL、SQLite 等关系数据库。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from ..context import PipelineContext
from ..exceptions import ConnectorError, RetryableError
from .base import BaseConnector

logger = logging.getLogger("etl.connector.database")


class DatabaseConnector(BaseConnector):
    """
    关系数据库连接器。

    配置 (config)::

        {
            "url": "mysql+pymysql://user:pass@host:3306/db",
            "pool_size": 5,
            "pool_recycle": 3600,
            "connect_timeout": 10,
        }

    阶段配置 (stage_config)::

        {
            "query": "SELECT * FROM audit_data WHERE status = :status",
            "params": {"status": "整改中"},
            "chunksize": 5000,          # 可选：分块读取
            "dataframe_key": "main",    # 可选：存入的 DataFrame 键名
        }
    """

    connector_type = "database"

    def __init__(self, config: dict[str, Any]):
        super().__init__(config)
        self._engine: Engine | None = None

    def connect(self) -> None:
        url = self.config.get("url", "")
        if not url:
            raise ConnectorError("数据库连接 URL 未配置", source="database")
        try:
            connect_args: dict[str, Any] = {}
            if url.startswith("sqlite"):
                connect_args["check_same_thread"] = False

            self._engine = create_engine(
                url,
                pool_size=self.config.get("pool_size", 5),
                pool_recycle=self.config.get("pool_recycle", 3600),
                connect_args=connect_args,
                future=True,
            )
            # 验证连接
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            self._connected = True
            logger.info("数据库连接成功: %s", _mask_url(url))
        except Exception as exc:
            raise ConnectorError(f"数据库连接失败: {exc}", source="database") from exc

    def extract(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        if not self._engine:
            self.connect()

        query = stage_config.get("query", "")
        if not query:
            raise ConnectorError("未指定查询语句 (query)", source="database")

        params = stage_config.get("params", {})
        chunksize = stage_config.get("chunksize", None)
        df_key = stage_config.get("dataframe_key", "main")

        try:
            if chunksize:
                # 分块读取大数据集
                chunks: list[pd.DataFrame] = []
                for chunk in pd.read_sql(query, self._engine, params=params, chunksize=chunksize):
                    chunks.append(chunk)
                    logger.debug("读取分块: %d 行", len(chunk))
                df = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
            else:
                df = pd.read_sql(query, self._engine, params=params)

            ctx.set_dataframe(df, df_key)
            ctx.use_dataframe(df_key)
            ctx.add_lineage(source=f"database:{_mask_url(self.config.get('url', ''))}", target=df_key, columns=list(df.columns))
            logger.info("数据库提取完成: %d 行 x %d 列", len(df), len(df.columns))
            return ctx

        except Exception as exc:
            if "Lost connection" in str(exc) or "timeout" in str(exc).lower():
                raise RetryableError(f"数据库读取临时失败: {exc}") from exc
            raise ConnectorError(f"数据库查询执行失败: {exc}", source="database") from exc

    def execute(self, sql: str, params: dict[str, Any] | None = None) -> None:
        """执行非查询 SQL（DDL/DML）。"""
        if not self._engine:
            self.connect()
        with self._engine.connect() as conn:
            conn.execute(text(sql), params or {})
            conn.commit()

    def test_connection(self) -> dict[str, Any]:
        try:
            self.connect()
            with self._engine.connect() as conn:  # type: ignore[union-attr]
                result = conn.execute(text("SELECT 1"))
                result.fetchone()
            return {"success": True, "message": "数据库连接正常"}
        except Exception as exc:
            return {"success": False, "message": str(exc)}

    def close(self) -> None:
        if self._engine:
            self._engine.dispose()
            self._engine = None
        super().close()

    @property
    def engine(self) -> Engine | None:
        return self._engine


def _mask_url(url: str) -> str:
    """遮蔽连接字符串中的密码。"""
    if "@" in url and ":" in url:
        parts = url.split("@")
        prefix = parts[0]
        if ":" in prefix:
            schema_user = prefix.rsplit(":", 1)[0]
            return f"{schema_user}:***@{'@'.join(parts[1:])}"
    return url
