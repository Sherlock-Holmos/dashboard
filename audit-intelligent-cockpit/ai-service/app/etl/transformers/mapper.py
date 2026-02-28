"""字段映射转换器 — 列重命名、计算列、常量列、表达式求值。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import TransformError
from .base import BaseTransformer

logger = logging.getLogger("etl.transformer.mapper")


class FieldMapper(BaseTransformer):
    """
    字段映射转换器。

    阶段配置 (stage_config)::

        {
            "rename": {"old_col": "new_col"},
            "select": ["col1", "col2"],          # 仅保留这些列
            "computed": [
                {
                    "name": "full_name",
                    "expression": "dept_name + '-' + owner",
                },
                {
                    "name": "overdue_days",
                    "expression": "(today - due_date).dt.days",
                },
                {
                    "name": "risk_score",
                    "expression": "amount * weight",
                },
            ],
            "constants": {
                "data_source": "ERP系统",
                "etl_version": "1.0",
            },
            "drop": ["tmp_col"],
            "reorder": ["id", "name", "status"],  # 可选列顺序
        }
    """

    transformer_type = "mapper"

    def transform(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        df = ctx.df.copy()
        before_cols = list(df.columns)

        # 1. 重命名
        rename_map = stage_config.get("rename", {})
        if rename_map:
            df = df.rename(columns=rename_map)

        # 2. 添加常量列
        constants = stage_config.get("constants", {})
        for col_name, value in constants.items():
            df[col_name] = value

        # 3. 计算列
        computed = stage_config.get("computed", [])
        for comp in computed:
            col_name = comp.get("name", "")
            expression = comp.get("expression", "")
            if not col_name or not expression:
                continue
            try:
                df[col_name] = self._eval_expression(df, expression, ctx)
                logger.debug("计算列 [%s] = %s", col_name, expression)
            except Exception as exc:
                logger.warning("计算列 [%s] 失败: %s (表达式: %s)", col_name, exc, expression)
                df[col_name] = None

        # 4. 选择列
        select = stage_config.get("select", [])
        if select:
            existing = [c for c in select if c in df.columns]
            df = df[existing]

        # 5. 删除列
        drop = stage_config.get("drop", [])
        if drop:
            existing = [c for c in drop if c in df.columns]
            df = df.drop(columns=existing)

        # 6. 列排序
        reorder = stage_config.get("reorder", [])
        if reorder:
            existing = [c for c in reorder if c in df.columns]
            remaining = [c for c in df.columns if c not in existing]
            df = df[existing + remaining]

        ctx.df = df
        after_cols = list(df.columns)
        logger.info("字段映射: %d → %d 列", len(before_cols), len(after_cols))
        return ctx

    def _eval_expression(self, df: pd.DataFrame, expression: str, ctx: PipelineContext) -> pd.Series:
        """
        安全地求值表达式。

        支持：
        - 简单列引用和运算: "col_a + col_b"
        - 字符串拼接: "col_a + '-' + col_b"
        - 使用 today 变量
        """
        from datetime import date, datetime

        # 构建安全的求值上下文
        local_vars = {col: df[col] for col in df.columns if col.isidentifier()}
        local_vars["today"] = pd.Timestamp(date.today())
        local_vars["now"] = pd.Timestamp(datetime.now())
        local_vars["pd"] = pd
        local_vars["np"] = __import__("numpy")

        return eval(expression, {"__builtins__": {}}, local_vars)  # noqa: S307
