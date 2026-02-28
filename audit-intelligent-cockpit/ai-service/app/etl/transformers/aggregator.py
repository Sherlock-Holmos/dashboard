"""数据聚合转换器 — 分组聚合、窗口函数、透视表。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import TransformError
from .base import BaseTransformer

logger = logging.getLogger("etl.transformer.aggregator")


class DataAggregator(BaseTransformer):
    """
    数据聚合转换器。

    阶段配置 (stage_config)::

        {
            "mode": "groupby",                      # groupby | pivot | window | summary
            # ── groupby 模式 ──
            "group_by": ["department_id", "issue_type"],
            "agg": {
                "id": "count",
                "amount": ["sum", "mean", "max"],
            },
            "agg_rename": {
                "id_count": "issue_count",
                "amount_sum": "total_amount",
            },
            # ── pivot 模式 ──
            "pivot_index": "department",
            "pivot_columns": "status",
            "pivot_values": "id",
            "pivot_aggfunc": "count",
            "pivot_fill_value": 0,
            # ── window 模式 ──
            "window_column": "created_at",
            "window_functions": [
                {"name": "rolling_avg", "column": "amount", "func": "mean", "window": 7},
                {"name": "cumulative_sum", "column": "amount", "func": "cumsum"},
                {"name": "rank", "column": "amount", "func": "rank", "ascending": false},
            ],
            "partition_by": ["department_id"],
            # ── summary 模式 ──
            "summary_columns": ["amount", "rate"],  # 生成描述性统计
        }
    """

    transformer_type = "aggregator"

    def transform(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        mode = stage_config.get("mode", "groupby")
        df = ctx.df.copy()
        before = len(df)

        try:
            if mode == "groupby":
                df = self._groupby(df, stage_config)
            elif mode == "pivot":
                df = self._pivot(df, stage_config)
            elif mode == "window":
                df = self._window(df, stage_config)
            elif mode == "summary":
                df = self._summary(df, stage_config)
            else:
                raise TransformError(f"未知聚合模式: {mode}", transformer="aggregator")
        except TransformError:
            raise
        except Exception as exc:
            raise TransformError(f"聚合操作失败: {exc}", transformer="aggregator") from exc

        ctx.df = df
        self._log_transform(f"aggregator({mode})", before, len(df))
        return ctx

    def _groupby(self, df: pd.DataFrame, config: dict) -> pd.DataFrame:
        group_by = config.get("group_by", [])
        agg = config.get("agg", {})
        if not group_by or not agg:
            raise TransformError("groupby 聚合需要 group_by 和 agg 参数", transformer="aggregator")

        # 验证列存在
        missing_cols = [c for c in group_by if c not in df.columns]
        if missing_cols:
            raise TransformError(f"分组列不存在: {missing_cols}", transformer="aggregator")

        result = df.groupby(group_by, as_index=False).agg(agg)

        # 扁平化多级列名
        if isinstance(result.columns, pd.MultiIndex):
            result.columns = [
                f"{col[0]}_{col[1]}" if col[1] else col[0]
                for col in result.columns
            ]

        # 重命名
        rename = config.get("agg_rename", {})
        if rename:
            result = result.rename(columns=rename)

        return result

    def _pivot(self, df: pd.DataFrame, config: dict) -> pd.DataFrame:
        index = config.get("pivot_index")
        columns = config.get("pivot_columns")
        values = config.get("pivot_values")
        aggfunc = config.get("pivot_aggfunc", "count")
        fill_value = config.get("pivot_fill_value", 0)

        result = pd.pivot_table(
            df,
            index=index,
            columns=columns,
            values=values,
            aggfunc=aggfunc,
            fill_value=fill_value,
        ).reset_index()

        # 扁平化列名
        if isinstance(result.columns, pd.MultiIndex):
            result.columns = [
                f"{col[0]}_{col[1]}" if col[1] else col[0]
                for col in result.columns
            ]

        return result

    def _window(self, df: pd.DataFrame, config: dict) -> pd.DataFrame:
        window_col = config.get("window_column", "")
        functions = config.get("window_functions", [])
        partition_by = config.get("partition_by", [])

        if window_col and window_col in df.columns:
            df = df.sort_values(window_col)

        for wf in functions:
            name = wf.get("name", "")
            col = wf.get("column", "")
            func = wf.get("func", "")
            window = wf.get("window", 7)

            if col not in df.columns:
                continue

            if partition_by:
                grouped = df.groupby(partition_by)[col]
            else:
                grouped = df[col]

            if func == "mean":
                if partition_by:
                    df[name] = grouped.transform(lambda x: x.rolling(window, min_periods=1).mean())
                else:
                    df[name] = grouped.rolling(window, min_periods=1).mean()
            elif func == "sum":
                if partition_by:
                    df[name] = grouped.transform(lambda x: x.rolling(window, min_periods=1).sum())
                else:
                    df[name] = grouped.rolling(window, min_periods=1).sum()
            elif func == "cumsum":
                if partition_by:
                    df[name] = grouped.transform("cumsum")
                else:
                    df[name] = grouped.cumsum()
            elif func == "rank":
                ascending = wf.get("ascending", True)
                if partition_by:
                    df[name] = grouped.transform(lambda x: x.rank(ascending=ascending))
                else:
                    df[name] = grouped.rank(ascending=ascending)
            elif func == "pct_change":
                if partition_by:
                    df[name] = grouped.transform(lambda x: x.pct_change())
                else:
                    df[name] = grouped.pct_change()

        return df

    def _summary(self, df: pd.DataFrame, config: dict) -> pd.DataFrame:
        columns = config.get("summary_columns", [])
        if not columns:
            columns = df.select_dtypes(include=["number"]).columns.tolist()
        existing = [c for c in columns if c in df.columns]
        if not existing:
            return pd.DataFrame()
        return df[existing].describe().T.reset_index().rename(columns={"index": "column"})
