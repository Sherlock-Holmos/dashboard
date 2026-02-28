"""数据校验转换器 — 业务规则校验、数据完整性检查。"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import TransformError, ValidationError
from .base import BaseTransformer

logger = logging.getLogger("etl.transformer.validator")


class DataValidator(BaseTransformer):
    """
    数据校验转换器 — 在管道中嵌入业务规则校验。

    阶段配置 (stage_config)::

        {
            "rules": [
                {
                    "name": "id_not_null",
                    "column": "id",
                    "check": "not_null",
                    "severity": "error",        # error | warning
                },
                {
                    "name": "status_valid",
                    "column": "status",
                    "check": "in_set",
                    "values": ["整改中", "已完成", "未启动"],
                    "severity": "error",
                },
                {
                    "name": "amount_positive",
                    "column": "amount",
                    "check": "range",
                    "min": 0,
                    "max": 1000000,
                    "severity": "warning",
                },
                {
                    "name": "date_format",
                    "column": "due_date",
                    "check": "date_format",
                    "format": "%Y-%m-%d",
                    "severity": "warning",
                },
                {
                    "name": "unique_id",
                    "column": "id",
                    "check": "unique",
                    "severity": "error",
                },
                {
                    "name": "regex_match",
                    "column": "email",
                    "check": "regex",
                    "pattern": r"^[\\w.]+@[\\w.]+\\.\\w+$",
                    "severity": "warning",
                },
                {
                    "name": "min_rows",
                    "check": "row_count",
                    "min": 10,
                    "severity": "error",
                },
            ],
            "on_failure": "filter",    # filter(清除不合规行) | raise(抛异常) | flag(标记列)
            "flag_column": "_valid",   # on_failure=flag 时的标记列名
        }
    """

    transformer_type = "validator"

    def transform(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        rules = stage_config.get("rules", [])
        on_failure = stage_config.get("on_failure", "flag")
        flag_column = stage_config.get("flag_column", "_valid")

        if not rules:
            return ctx

        df = ctx.df.copy()
        before = len(df)
        all_failures: list[dict[str, Any]] = []

        # 每条规则生成违规掩码
        invalid_mask = pd.Series(False, index=df.index)

        for rule in rules:
            name = rule.get("name", "unnamed")
            check = rule.get("check", "")
            severity = rule.get("severity", "warning")
            column = rule.get("column", "")

            rule_failures = self._check_rule(df, rule)
            if rule_failures:
                for f in rule_failures:
                    f["rule"] = name
                    f["severity"] = severity
                all_failures.extend(rule_failures)

                if severity == "error":
                    failed_indices = [f["row_index"] for f in rule_failures if f.get("row_index") is not None]
                    if failed_indices:
                        invalid_mask.iloc[failed_indices] = True

                logger.warning(
                    "校验规则 [%s] 发现 %d 条违规 (severity=%s)",
                    name, len(rule_failures), severity,
                )

        # 记录到上下文
        for f in all_failures[:100]:
            ctx.add_error("validator", f"{f.get('rule')}: {f.get('message', '')}", f.get("row_index"))

        # 处理策略
        if all_failures:
            error_failures = [f for f in all_failures if f["severity"] == "error"]
            if on_failure == "raise" and error_failures:
                raise ValidationError(
                    f"数据校验失败: {len(error_failures)} 条 error 级别违规",
                    failures=error_failures[:20],
                )
            elif on_failure == "filter":
                df = df[~invalid_mask].reset_index(drop=True)
            elif on_failure == "flag":
                df[flag_column] = ~invalid_mask

        ctx.df = df
        self._log_transform("validator", before, len(df))
        return ctx

    def _check_rule(self, df: pd.DataFrame, rule: dict) -> list[dict[str, Any]]:
        check = rule.get("check", "")
        column = rule.get("column", "")
        failures: list[dict[str, Any]] = []

        if check == "row_count":
            min_rows = rule.get("min", 0)
            max_rows = rule.get("max", float("inf"))
            if len(df) < min_rows:
                failures.append({"message": f"行数 {len(df)} 低于最小要求 {min_rows}", "row_index": None})
            if len(df) > max_rows:
                failures.append({"message": f"行数 {len(df)} 超出最大限制 {max_rows}", "row_index": None})
            return failures

        if column not in df.columns:
            failures.append({"message": f"列 [{column}] 不存在", "row_index": None})
            return failures

        if check == "not_null":
            null_mask = df[column].isna()
            for idx in df.index[null_mask]:
                failures.append({"message": f"列 [{column}] 行 {idx} 为空", "row_index": int(idx)})

        elif check == "unique":
            dup_mask = df[column].duplicated(keep=False)
            for idx in df.index[dup_mask]:
                failures.append({"message": f"列 [{column}] 行 {idx} 重复值: {df[column].iloc[idx]}", "row_index": int(idx)})

        elif check == "in_set":
            values = rule.get("values", [])
            invalid = ~df[column].isin(values) & df[column].notna()
            for idx in df.index[invalid]:
                failures.append({
                    "message": f"列 [{column}] 行 {idx} 值 '{df[column].iloc[idx]}' 不在允许范围 {values}",
                    "row_index": int(idx),
                })

        elif check == "range":
            min_val = rule.get("min", float("-inf"))
            max_val = rule.get("max", float("inf"))
            numeric = pd.to_numeric(df[column], errors="coerce")
            out_of_range = (numeric < min_val) | (numeric > max_val)
            for idx in df.index[out_of_range & numeric.notna()]:
                failures.append({
                    "message": f"列 [{column}] 行 {idx} 值 {df[column].iloc[idx]} 超出范围 [{min_val}, {max_val}]",
                    "row_index": int(idx),
                })

        elif check == "regex":
            import re
            pattern = rule.get("pattern", "")
            compiled = re.compile(pattern)
            for idx, val in df[column].items():
                if pd.notna(val) and not compiled.match(str(val)):
                    failures.append({
                        "message": f"列 [{column}] 行 {idx} 值 '{val}' 不匹配正则 {pattern}",
                        "row_index": int(idx),
                    })

        elif check == "date_format":
            date_fmt = rule.get("format", "%Y-%m-%d")
            for idx, val in df[column].items():
                if pd.notna(val):
                    try:
                        pd.to_datetime(str(val), format=date_fmt)
                    except (ValueError, TypeError):
                        failures.append({
                            "message": f"列 [{column}] 行 {idx} 日期格式不符: {val}",
                            "row_index": int(idx),
                        })

        elif check == "not_empty":
            empty_mask = df[column].astype(str).str.strip().eq("") | df[column].isna()
            for idx in df.index[empty_mask]:
                failures.append({"message": f"列 [{column}] 行 {idx} 为空字符串", "row_index": int(idx)})

        return failures
