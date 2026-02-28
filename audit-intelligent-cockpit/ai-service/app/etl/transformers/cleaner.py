"""数据清洗转换器 — 空值处理、去重、类型转换、异常值过滤。"""

from __future__ import annotations

import logging
import re
from typing import Any

import numpy as np
import pandas as pd

from ..context import PipelineContext
from ..exceptions import TransformError
from .base import BaseTransformer

logger = logging.getLogger("etl.transformer.cleaner")


class DataCleaner(BaseTransformer):
    """
    数据清洗转换器。

    阶段配置 (stage_config)::

        {
            "operations": [
                {
                    "type": "drop_nulls",              # 删除含空值的行
                    "columns": ["owner", "dept_id"],   # 指定列，空则全部
                    "how": "any",                      # any | all
                },
                {
                    "type": "fill_nulls",              # 填充空值
                    "fills": {
                        "status": "未知",
                        "amount": 0,
                        "rate": "mean",                # mean/median/mode/ffill/bfill
                    }
                },
                {
                    "type": "dedup",                   # 去重
                    "columns": ["id"],                 # 去重依据列
                    "keep": "last",                    # first | last | false
                },
                {
                    "type": "drop_columns",            # 删除列
                    "columns": ["tmp_col", "_internal"],
                },
                {
                    "type": "rename_columns",          # 重命名列
                    "mapping": {"old_name": "new_name"},
                },
                {
                    "type": "cast_types",              # 类型转换
                    "types": {
                        "id": "int64",
                        "amount": "float64",
                        "created_at": "datetime",
                        "due_date": "date",
                    },
                },
                {
                    "type": "trim_strings",            # 去除字符串首尾空白
                    "columns": [],                     # 空 = 所有字符串列
                },
                {
                    "type": "filter_rows",             # 行过滤
                    "conditions": [
                        {"column": "amount", "op": ">", "value": 0},
                        {"column": "status", "op": "in", "value": ["整改中", "已完成"]},
                    ],
                },
                {
                    "type": "outlier_removal",         # 异常值移除
                    "columns": ["amount"],
                    "method": "iqr",                   # iqr | zscore
                    "threshold": 1.5,                  # IQR 倍数或 z-score 阈值
                },
                {
                    "type": "standardize_text",        # 文本标准化
                    "columns": ["owner"],
                    "operations": ["strip", "lower", "remove_special"],
                },
            ]
        }
    """

    transformer_type = "cleaner"

    def transform(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        operations = stage_config.get("operations", [])
        if not operations:
            return ctx

        df = ctx.df.copy()
        before = len(df)

        for op in operations:
            op_type = op.get("type", "")
            try:
                df = self._apply_operation(df, op_type, op, ctx)
            except Exception as exc:
                raise TransformError(f"清洗操作 [{op_type}] 失败: {exc}", transformer="cleaner") from exc

        ctx.df = df
        self._log_transform("cleaner", before, len(df))
        return ctx

    def _apply_operation(
        self, df: pd.DataFrame, op_type: str, op: dict[str, Any], ctx: PipelineContext
    ) -> pd.DataFrame:
        handlers = {
            "drop_nulls": self._drop_nulls,
            "fill_nulls": self._fill_nulls,
            "dedup": self._dedup,
            "drop_columns": self._drop_columns,
            "rename_columns": self._rename_columns,
            "cast_types": self._cast_types,
            "trim_strings": self._trim_strings,
            "filter_rows": self._filter_rows,
            "outlier_removal": self._outlier_removal,
            "standardize_text": self._standardize_text,
        }
        handler = handlers.get(op_type)
        if not handler:
            logger.warning("未知清洗操作: %s", op_type)
            return df
        return handler(df, op)

    # ── 具体操作实现 ──

    def _drop_nulls(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        columns = op.get("columns", None) or None
        how = op.get("how", "any")
        return df.dropna(subset=columns, how=how).reset_index(drop=True)

    def _fill_nulls(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        fills: dict[str, Any] = op.get("fills", {})
        for col, fill_val in fills.items():
            if col not in df.columns:
                continue
            if isinstance(fill_val, str):
                if fill_val == "mean":
                    df[col] = df[col].fillna(df[col].mean())
                elif fill_val == "median":
                    df[col] = df[col].fillna(df[col].median())
                elif fill_val == "mode":
                    mode_val = df[col].mode()
                    df[col] = df[col].fillna(mode_val.iloc[0] if len(mode_val) > 0 else None)
                elif fill_val == "ffill":
                    df[col] = df[col].ffill()
                elif fill_val == "bfill":
                    df[col] = df[col].bfill()
                else:
                    df[col] = df[col].fillna(fill_val)
            else:
                df[col] = df[col].fillna(fill_val)
        return df

    def _dedup(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        columns = op.get("columns", None)
        keep = op.get("keep", "last")
        subset = columns if columns else None
        return df.drop_duplicates(subset=subset, keep=keep).reset_index(drop=True)

    def _drop_columns(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        columns = op.get("columns", [])
        existing = [c for c in columns if c in df.columns]
        return df.drop(columns=existing)

    def _rename_columns(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        mapping: dict[str, str] = op.get("mapping", {})
        return df.rename(columns=mapping)

    def _cast_types(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        types: dict[str, str] = op.get("types", {})
        for col, dtype in types.items():
            if col not in df.columns:
                continue
            try:
                if dtype == "datetime":
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                elif dtype == "date":
                    df[col] = pd.to_datetime(df[col], errors="coerce").dt.date
                elif dtype in ("int", "int64", "int32"):
                    df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
                elif dtype in ("float", "float64"):
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                elif dtype == "str":
                    df[col] = df[col].astype(str)
                elif dtype == "bool":
                    df[col] = df[col].astype(bool)
                else:
                    df[col] = df[col].astype(dtype)
            except Exception as exc:
                logger.warning("列 [%s] 类型转换为 %s 失败: %s", col, dtype, exc)
        return df

    def _trim_strings(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        columns = op.get("columns", [])
        if not columns:
            columns = df.select_dtypes(include=["object"]).columns.tolist()
        for col in columns:
            if col in df.columns and df[col].dtype == "object":
                df[col] = df[col].str.strip()
        return df

    def _filter_rows(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        conditions = op.get("conditions", [])
        mask = pd.Series(True, index=df.index)
        for cond in conditions:
            col = cond.get("column", "")
            operator = cond.get("op", "==")
            value = cond.get("value")
            if col not in df.columns:
                continue
            if operator == "==":
                mask &= df[col] == value
            elif operator == "!=":
                mask &= df[col] != value
            elif operator == ">":
                mask &= df[col] > value
            elif operator == ">=":
                mask &= df[col] >= value
            elif operator == "<":
                mask &= df[col] < value
            elif operator == "<=":
                mask &= df[col] <= value
            elif operator == "in":
                mask &= df[col].isin(value)
            elif operator == "not_in":
                mask &= ~df[col].isin(value)
            elif operator == "contains":
                mask &= df[col].astype(str).str.contains(str(value), na=False)
            elif operator == "regex":
                mask &= df[col].astype(str).str.match(str(value), na=False)
        return df[mask].reset_index(drop=True)

    def _outlier_removal(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        columns = op.get("columns", [])
        method = op.get("method", "iqr")
        threshold = op.get("threshold", 1.5)

        mask = pd.Series(True, index=df.index)
        for col in columns:
            if col not in df.columns:
                continue
            series = pd.to_numeric(df[col], errors="coerce")
            if method == "iqr":
                q1 = series.quantile(0.25)
                q3 = series.quantile(0.75)
                iqr = q3 - q1
                lower = q1 - threshold * iqr
                upper = q3 + threshold * iqr
                mask &= (series >= lower) & (series <= upper) | series.isna()
            elif method == "zscore":
                mean = series.mean()
                std = series.std()
                if std > 0:
                    z_scores = ((series - mean) / std).abs()
                    mask &= (z_scores <= threshold) | series.isna()
        return df[mask].reset_index(drop=True)

    def _standardize_text(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        columns = op.get("columns", [])
        operations = op.get("operations", ["strip"])
        for col in columns:
            if col not in df.columns or df[col].dtype != "object":
                continue
            for text_op in operations:
                if text_op == "strip":
                    df[col] = df[col].str.strip()
                elif text_op == "lower":
                    df[col] = df[col].str.lower()
                elif text_op == "upper":
                    df[col] = df[col].str.upper()
                elif text_op == "remove_special":
                    df[col] = df[col].str.replace(r'[^\w\s\u4e00-\u9fff]', '', regex=True)
        return df
