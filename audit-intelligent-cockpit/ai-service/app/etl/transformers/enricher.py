"""数据富化转换器 — 关联查找、维表关联、派生指标计算。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import TransformError
from .base import BaseTransformer

logger = logging.getLogger("etl.transformer.enricher")


class DataEnricher(BaseTransformer):
    """
    数据富化转换器 — 将维度数据与事实数据关联。

    阶段配置 (stage_config)::

        {
            "operations": [
                {
                    "type": "merge",               # 合并另一个 DataFrame
                    "right_key": "departments",    # ctx 中的 DataFrame key
                    "left_on": "department_id",
                    "right_on": "id",
                    "how": "left",                 # left | right | inner | outer
                    "columns": ["name"],           # 仅保留右表的这些列
                    "suffix": "_dept",
                },
                {
                    "type": "lookup",              # 查找表映射
                    "column": "status",
                    "mapping": {
                        "整改中": {"label": "进行中", "priority": 2},
                        "已完成": {"label": "完成", "priority": 0},
                        "未启动": {"label": "待处理", "priority": 3},
                    },
                    "target_columns": ["status_label", "status_priority"],
                    "default": {"label": "未知", "priority": 1},
                },
                {
                    "type": "derived",             # 派生字段
                    "derivations": [
                        {
                            "name": "is_overdue",
                            "logic": "binary",     # binary | category | formula
                            "column": "overdue_days",
                            "condition": "> 0",
                            "true_value": 1,
                            "false_value": 0,
                        },
                        {
                            "name": "risk_level",
                            "logic": "category",
                            "column": "overdue_days",
                            "bins": [0, 7, 30, 90, 999],
                            "labels": ["正常", "轻微", "中等", "严重"],
                        },
                    ],
                },
                {
                    "type": "date_features",       # 日期特征提取
                    "column": "created_at",
                    "features": ["year", "month", "quarter", "weekday", "day_of_year"],
                    "prefix": "created",
                },
            ]
        }
    """

    transformer_type = "enricher"

    def transform(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        operations = stage_config.get("operations", [])
        df = ctx.df.copy()
        before_cols = len(df.columns)

        for op in operations:
            op_type = op.get("type", "")
            try:
                if op_type == "merge":
                    df = self._merge(df, ctx, op)
                elif op_type == "lookup":
                    df = self._lookup(df, op)
                elif op_type == "derived":
                    df = self._derived(df, op)
                elif op_type == "date_features":
                    df = self._date_features(df, op)
                else:
                    logger.warning("未知富化操作: %s", op_type)
            except Exception as exc:
                raise TransformError(f"富化操作 [{op_type}] 失败: {exc}", transformer="enricher") from exc

        ctx.df = df
        logger.info("数据富化: %d → %d 列", before_cols, len(df.columns))
        return ctx

    def _merge(self, df: pd.DataFrame, ctx: PipelineContext, op: dict) -> pd.DataFrame:
        right_key = op.get("right_key", "")
        right_df = ctx.get_dataframe(right_key)
        if right_df.empty:
            logger.warning("右表 [%s] 为空，跳过 merge", right_key)
            return df

        left_on = op.get("left_on", "")
        right_on = op.get("right_on", "")
        how = op.get("how", "left")
        columns = op.get("columns", [])
        suffix = op.get("suffix", "_r")

        if columns:
            # 只保留关联键 + 指定列
            keep_cols = [right_on] + [c for c in columns if c != right_on]
            right_df = right_df[[c for c in keep_cols if c in right_df.columns]]

        result = df.merge(
            right_df,
            left_on=left_on,
            right_on=right_on,
            how=how,
            suffixes=("", suffix),
        )

        # 清理多余的关联键列
        dup_key = f"{right_on}{suffix}"
        if dup_key in result.columns and right_on in result.columns:
            result = result.drop(columns=[dup_key])

        ctx.add_lineage(source=right_key, target="main", transform="merge", columns=columns)
        return result

    def _lookup(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        column = op.get("column", "")
        mapping = op.get("mapping", {})
        target_columns = op.get("target_columns", [])
        default = op.get("default", {})

        if column not in df.columns:
            return df

        if target_columns:
            # 映射到多个目标列
            for i, target_col in enumerate(target_columns):
                keys = list(list(mapping.values())[0].keys()) if mapping else []
                if i < len(keys):
                    key = keys[i]
                    mapped = df[column].map(
                        {k: v.get(key) for k, v in mapping.items()}
                    )
                    fill_val = default.get(key)
                    df[target_col] = mapped.fillna(fill_val) if fill_val is not None else mapped
        else:
            # 简单值映射
            simple_map = {k: v if not isinstance(v, dict) else str(v) for k, v in mapping.items()}
            df[f"{column}_mapped"] = df[column].map(simple_map)

        return df

    def _derived(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        derivations = op.get("derivations", [])
        for d in derivations:
            name = d.get("name", "")
            logic = d.get("logic", "binary")
            col = d.get("column", "")

            if not name or col not in df.columns:
                continue

            if logic == "binary":
                condition = d.get("condition", "> 0")
                true_val = d.get("true_value", 1)
                false_val = d.get("false_value", 0)
                numeric = pd.to_numeric(df[col], errors="coerce")
                df[name] = false_val
                if "> " in condition:
                    threshold = float(condition.replace(">", "").replace("=", "").strip())
                    df.loc[numeric > threshold, name] = true_val
                elif "< " in condition:
                    threshold = float(condition.replace("<", "").replace("=", "").strip())
                    df.loc[numeric < threshold, name] = true_val
                elif "==" in condition:
                    threshold = condition.replace("==", "").strip()
                    df.loc[df[col].astype(str) == threshold, name] = true_val

            elif logic == "category":
                bins = d.get("bins", [])
                labels = d.get("labels", [])
                if bins and labels and len(labels) == len(bins) - 1:
                    numeric = pd.to_numeric(df[col], errors="coerce")
                    df[name] = pd.cut(numeric, bins=bins, labels=labels, include_lowest=True)

        return df

    def _date_features(self, df: pd.DataFrame, op: dict) -> pd.DataFrame:
        column = op.get("column", "")
        features = op.get("features", ["year", "month", "weekday"])
        prefix = op.get("prefix", column)

        if column not in df.columns:
            return df

        dt = pd.to_datetime(df[column], errors="coerce")
        feature_map = {
            "year": dt.dt.year,
            "month": dt.dt.month,
            "quarter": dt.dt.quarter,
            "weekday": dt.dt.weekday,
            "day": dt.dt.day,
            "hour": dt.dt.hour,
            "day_of_year": dt.dt.dayofyear,
            "week_of_year": dt.dt.isocalendar().week if hasattr(dt.dt, "isocalendar") else dt.dt.week,
            "is_weekend": dt.dt.weekday.isin([5, 6]).astype(int),
        }

        for feat in features:
            if feat in feature_map:
                df[f"{prefix}_{feat}"] = feature_map[feat]

        return df
