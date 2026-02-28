"""数据剖析器 — 自动生成 DataFrame 剖析报告（统计特征、分布、相关性）。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
import numpy as np

logger = logging.getLogger("etl.quality.profiler")


class DataProfiler:
    """
    数据剖析器 — 对 DataFrame 做全面的统计分析。

    用法::

        profiler = DataProfiler()
        profile = profiler.profile(df)
    """

    def profile(self, df: pd.DataFrame) -> dict[str, Any]:
        """生成完整数据剖析报告。"""
        if df.empty:
            return {"status": "empty", "rows": 0, "columns": 0}

        report: dict[str, Any] = {
            "overview": self._overview(df),
            "columns": {},
            "correlations": self._correlations(df),
            "missing_matrix": self._missing_matrix(df),
        }

        for col in df.columns:
            report["columns"][col] = self._profile_column(df, col)

        return report

    def _overview(self, df: pd.DataFrame) -> dict:
        memory_mb = round(df.memory_usage(deep=True).sum() / (1024 * 1024), 3)
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "memory_mb": memory_mb,
            "duplicate_rows": int(df.duplicated().sum()),
            "total_nulls": int(df.isnull().sum().sum()),
            "completeness": round((1 - df.isnull().sum().sum() / (df.shape[0] * df.shape[1])) * 100, 2),
            "dtypes": df.dtypes.astype(str).value_counts().to_dict(),
        }

    def _profile_column(self, df: pd.DataFrame, col: str) -> dict[str, Any]:
        series = df[col]
        total = len(series)
        non_null = int(series.notna().sum())
        null_count = total - non_null
        unique = int(series.nunique())

        profile: dict[str, Any] = {
            "dtype": str(series.dtype),
            "non_null": non_null,
            "null_count": null_count,
            "null_rate": round(null_count / total * 100, 2) if total else 0,
            "unique_count": unique,
            "is_unique": unique == non_null,
        }

        if pd.api.types.is_numeric_dtype(series) and non_null > 0:
            profile.update(self._numeric_profile(series))
        elif series.dtype == "object" and non_null > 0:
            profile.update(self._text_profile(series))
        elif pd.api.types.is_datetime64_any_dtype(series) and non_null > 0:
            profile.update(self._datetime_profile(series))

        return profile

    def _numeric_profile(self, series: pd.Series) -> dict:
        clean = series.dropna()
        percentiles = clean.quantile([0.05, 0.25, 0.5, 0.75, 0.95]).to_dict()
        return {
            "type": "numeric",
            "min": float(clean.min()),
            "max": float(clean.max()),
            "mean": round(float(clean.mean()), 4),
            "median": round(float(clean.median()), 4),
            "std": round(float(clean.std()), 4) if len(clean) > 1 else 0,
            "skewness": round(float(clean.skew()), 4) if len(clean) > 2 else 0,
            "kurtosis": round(float(clean.kurtosis()), 4) if len(clean) > 3 else 0,
            "zeros": int((clean == 0).sum()),
            "negatives": int((clean < 0).sum()),
            "percentiles": {f"p{int(k*100)}": round(float(v), 4) for k, v in percentiles.items()},
            "histogram": self._histogram(clean),
        }

    def _text_profile(self, series: pd.Series) -> dict:
        clean = series.dropna().astype(str)
        lengths = clean.str.len()
        return {
            "type": "text",
            "min_length": int(lengths.min()),
            "max_length": int(lengths.max()),
            "avg_length": round(float(lengths.mean()), 1),
            "empty_count": int((clean.str.strip() == "").sum()),
            "top_values": {str(k): int(v) for k, v in series.value_counts().head(10).items()},
            "value_count": int(series.nunique()),
        }

    def _datetime_profile(self, series: pd.Series) -> dict:
        clean = series.dropna()
        return {
            "type": "datetime",
            "min": str(clean.min()),
            "max": str(clean.max()),
            "range_days": int((clean.max() - clean.min()).days) if len(clean) > 1 else 0,
        }

    def _histogram(self, series: pd.Series, bins: int = 10) -> dict:
        try:
            counts, edges = np.histogram(series, bins=bins)
            return {
                "counts": counts.tolist(),
                "edges": [round(float(e), 4) for e in edges],
            }
        except Exception:
            return {}

    def _correlations(self, df: pd.DataFrame) -> dict:
        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
        if len(numeric_cols) < 2:
            return {}
        corr = df[numeric_cols].corr()
        # 只返回相关系数 > 0.5 的配对
        pairs = []
        for i in range(len(numeric_cols)):
            for j in range(i + 1, len(numeric_cols)):
                val = round(float(corr.iloc[i, j]), 4)
                if abs(val) > 0.5:
                    pairs.append({
                        "col_a": numeric_cols[i],
                        "col_b": numeric_cols[j],
                        "correlation": val,
                    })
        return {"strong_pairs": pairs}

    def _missing_matrix(self, df: pd.DataFrame) -> dict:
        """缺失值共现矩阵（简化版）。"""
        null_cols = [col for col in df.columns if df[col].isnull().any()]
        if len(null_cols) < 2:
            return {}
        co_missing = {}
        for i, col_a in enumerate(null_cols):
            for col_b in null_cols[i + 1:]:
                both_null = int((df[col_a].isna() & df[col_b].isna()).sum())
                if both_null > 0:
                    co_missing[f"{col_a}+{col_b}"] = both_null
        return co_missing
