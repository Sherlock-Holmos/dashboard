"""数据库加载器 — 支持 upsert、追加、全量替换等写入模式。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine

from ..context import PipelineContext
from ..exceptions import LoadError, RetryableError
from .base import BaseLoader

logger = logging.getLogger("etl.loader.database")


class DatabaseLoader(BaseLoader):
    """
    数据库加载器。

    配置 (config)::

        {
            "url": "mysql+pymysql://user:pass@host:3306/db",
            "pool_size": 5,
        }

    阶段配置 (stage_config)::

        {
            "table": "dim_department",
            "mode": "append",                # append | replace | upsert
            "if_exists": "append",           # pandas to_sql 参数
            "chunksize": 2000,
            "primary_key": "id",             # upsert 模式需要
            "update_columns": [],            # upsert 时更新的列（空=全部）
            "pre_sql": "DELETE FROM dim_department WHERE batch_id = :batch_id",
            "pre_sql_params": {"batch_id": "20250228"},
            "post_sql": "CALL sp_refresh_mv()",
            "dataframe_key": "main",
            "dtype": {},                     # 可选 SQLAlchemy 类型映射
        }
    """

    loader_type = "database"

    def __init__(self, config: dict[str, Any]):
        super().__init__(config)
        self._engine: Engine | None = None

    def _ensure_engine(self) -> Engine:
        if self._engine is None:
            url = self.config.get("url", "")
            if not url:
                raise LoadError("数据库 URL 未配置", target="database")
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
        return self._engine

    def load(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        engine = self._ensure_engine()
        table = stage_config.get("table", "")
        if not table:
            raise LoadError("目标表名未配置 (table)", target="database")

        mode = stage_config.get("mode", "append")
        df_key = stage_config.get("dataframe_key", "main")
        df = ctx.get_dataframe(df_key)

        if df.empty:
            logger.warning("数据为空，跳过写入表 [%s]", table)
            return ctx

        chunksize = stage_config.get("chunksize", 2000)
        pre_sql = stage_config.get("pre_sql", "")
        pre_sql_params = stage_config.get("pre_sql_params", {})
        post_sql = stage_config.get("post_sql", "")
        dtype = stage_config.get("dtype", None)

        try:
            # 执行前置 SQL
            if pre_sql:
                self._execute_sql(engine, pre_sql, pre_sql_params)
                logger.info("执行前置 SQL: %s", pre_sql[:100])

            if mode == "upsert":
                rows_affected = self._upsert(engine, df, table, stage_config)
            elif mode == "replace":
                df.to_sql(table, engine, if_exists="replace", index=False, chunksize=chunksize, dtype=dtype)
                rows_affected = len(df)
            else:  # append
                df.to_sql(table, engine, if_exists="append", index=False, chunksize=chunksize, dtype=dtype)
                rows_affected = len(df)

            # 执行后置 SQL
            if post_sql:
                self._execute_sql(engine, post_sql)
                logger.info("执行后置 SQL: %s", post_sql[:100])

            ctx.add_lineage(source=df_key, target=f"db:{table}", transform=f"load({mode})")
            logger.info("数据库加载完成: 表 [%s], 模式=%s, %d 行", table, mode, rows_affected)
            return ctx

        except LoadError:
            raise
        except Exception as exc:
            if "Lost connection" in str(exc) or "timeout" in str(exc).lower():
                raise RetryableError(f"数据库写入临时失败: {exc}") from exc
            raise LoadError(f"数据库写入失败: {exc}", target=table) from exc

    def _upsert(self, engine: Engine, df: pd.DataFrame, table: str, config: dict) -> int:
        """执行 upsert (INSERT ... ON DUPLICATE KEY UPDATE)。"""
        pk = config.get("primary_key", "id")
        update_columns = config.get("update_columns", [])
        if not update_columns:
            update_columns = [c for c in df.columns if c != pk]

        # 检测数据库方言
        dialect = engine.dialect.name

        rows = 0
        with engine.connect() as conn:
            for _, row in df.iterrows():
                cols = list(row.index)
                vals = {c: _convert_value(row[c]) for c in cols}

                if dialect == "mysql":
                    sql = self._mysql_upsert_sql(table, cols, update_columns)
                elif dialect == "postgresql":
                    sql = self._pg_upsert_sql(table, cols, pk, update_columns)
                else:
                    # SQLite fallback: INSERT OR REPLACE
                    sql = self._sqlite_upsert_sql(table, cols)

                conn.execute(text(sql), vals)
                rows += 1

            conn.commit()
        return rows

    def _mysql_upsert_sql(self, table: str, cols: list[str], update_cols: list[str]) -> str:
        col_str = ", ".join(cols)
        val_str = ", ".join(f":{c}" for c in cols)
        update_str = ", ".join(f"{c} = VALUES({c})" for c in update_cols)
        return f"INSERT INTO {table} ({col_str}) VALUES ({val_str}) ON DUPLICATE KEY UPDATE {update_str}"

    def _pg_upsert_sql(self, table: str, cols: list[str], pk: str, update_cols: list[str]) -> str:
        col_str = ", ".join(cols)
        val_str = ", ".join(f":{c}" for c in cols)
        update_str = ", ".join(f"{c} = EXCLUDED.{c}" for c in update_cols)
        return f"INSERT INTO {table} ({col_str}) VALUES ({val_str}) ON CONFLICT ({pk}) DO UPDATE SET {update_str}"

    def _sqlite_upsert_sql(self, table: str, cols: list[str]) -> str:
        col_str = ", ".join(cols)
        val_str = ", ".join(f":{c}" for c in cols)
        return f"INSERT OR REPLACE INTO {table} ({col_str}) VALUES ({val_str})"

    def _execute_sql(self, engine: Engine, sql: str, params: dict | None = None) -> None:
        with engine.connect() as conn:
            conn.execute(text(sql), params or {})
            conn.commit()

    def close(self) -> None:
        if self._engine:
            self._engine.dispose()
            self._engine = None


def _convert_value(val: Any) -> Any:
    """将 pandas 特殊类型转换为 Python 原生类型。"""
    if pd.isna(val):
        return None
    if hasattr(val, "item"):  # numpy scalar
        return val.item()
    return val
