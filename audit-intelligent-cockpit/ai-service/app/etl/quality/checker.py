"""数据质量检查器 — 综合数据质量评估与评分。"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import pandas as pd

from ..context import PipelineContext

logger = logging.getLogger("etl.quality.checker")


class DataQualityChecker:
    """
    数据质量检查器 — 对 DataFrame 执行综合质量评估。

    评估维度：
    - 完整性 (Completeness): 非空率
    - 唯一性 (Uniqueness): 唯一值比率
    - 一致性 (Consistency): 数据格式一致性
    - 时效性 (Timeliness): 数据更新时效
    - 准确性 (Accuracy): 业务规则符合率

    用法::

        checker = DataQualityChecker({})
        report = checker.check(ctx, {
            "dimensions": ["completeness", "uniqueness", "consistency"],
            "column_rules": {
                "status": {"valid_values": ["整改中", "已完成"]},
                "amount": {"min": 0, "max": 1000000},
            },
            "timestamp_column": "updated_at",
            "max_age_hours": 24,
        })
    """

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    def check(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        """执行数据质量检查，结果存入 ctx 元数据。"""
        df = ctx.df
        if df.empty:
            logger.warning("数据为空，跳过质量检查")
            return ctx

        dimensions = stage_config.get("dimensions", ["completeness", "uniqueness", "consistency"])
        column_rules = stage_config.get("column_rules", {})

        report: dict[str, Any] = {
            "checked_at": datetime.now().isoformat(),
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "dimensions": {},
            "column_details": {},
            "overall_score": 0.0,
        }

        scores: list[float] = []

        if "completeness" in dimensions:
            score, details = self._check_completeness(df)
            report["dimensions"]["completeness"] = {"score": score, "details": details}
            scores.append(score)

        if "uniqueness" in dimensions:
            score, details = self._check_uniqueness(df)
            report["dimensions"]["uniqueness"] = {"score": score, "details": details}
            scores.append(score)

        if "consistency" in dimensions:
            score, details = self._check_consistency(df, column_rules)
            report["dimensions"]["consistency"] = {"score": score, "details": details}
            scores.append(score)

        if "timeliness" in dimensions:
            ts_col = stage_config.get("timestamp_column", "")
            max_age = stage_config.get("max_age_hours", 24)
            score, details = self._check_timeliness(df, ts_col, max_age)
            report["dimensions"]["timeliness"] = {"score": score, "details": details}
            scores.append(score)

        if "accuracy" in dimensions:
            score, details = self._check_accuracy(df, column_rules)
            report["dimensions"]["accuracy"] = {"score": score, "details": details}
            scores.append(score)

        # 列级详情
        for col in df.columns:
            report["column_details"][col] = self._column_quality(df, col)

        report["overall_score"] = round(sum(scores) / len(scores), 2) if scores else 0.0

        # 质量等级
        overall = report["overall_score"]
        if overall >= 95:
            report["quality_level"] = "优秀"
        elif overall >= 85:
            report["quality_level"] = "良好"
        elif overall >= 70:
            report["quality_level"] = "一般"
        else:
            report["quality_level"] = "较差"

        # 将报告存入上下文
        ctx.set_dataframe(pd.DataFrame([report]), "quality_report")
        ctx.params["quality_report"] = report
        logger.info(
            "数据质量评估完成: 综合得分=%.1f%% (%s), %d 行 x %d 列",
            overall, report["quality_level"], len(df), len(df.columns),
        )
        return ctx

    def _check_completeness(self, df: pd.DataFrame) -> tuple[float, dict]:
        """完整性检查：非空率。"""
        total_cells = df.shape[0] * df.shape[1]
        null_cells = int(df.isnull().sum().sum())
        completeness = round((1 - null_cells / total_cells) * 100, 2) if total_cells else 0
        column_completeness = {}
        for col in df.columns:
            non_null = int(df[col].notna().sum())
            column_completeness[col] = round(non_null / len(df) * 100, 2) if len(df) else 0
        return completeness, {
            "total_cells": total_cells,
            "null_cells": null_cells,
            "null_rate": round(null_cells / total_cells * 100, 2) if total_cells else 0,
            "column_completeness": column_completeness,
        }

    def _check_uniqueness(self, df: pd.DataFrame) -> tuple[float, dict]:
        """唯一性检查：唯一值比率。"""
        total = len(df)
        duplicates = int(df.duplicated().sum())
        uniqueness = round((1 - duplicates / total) * 100, 2) if total else 100
        column_uniqueness = {}
        for col in df.columns:
            unique_count = int(df[col].nunique())
            column_uniqueness[col] = {
                "unique_count": unique_count,
                "unique_rate": round(unique_count / total * 100, 2) if total else 0,
            }
        return uniqueness, {"total_rows": total, "duplicate_rows": duplicates, "column_uniqueness": column_uniqueness}

    def _check_consistency(self, df: pd.DataFrame, rules: dict) -> tuple[float, dict]:
        """一致性检查：数据类型和格式一致性。"""
        issues: list[dict] = []
        total_checks = 0
        passed_checks = 0

        for col, rule in rules.items():
            if col not in df.columns:
                continue
            valid_values = rule.get("valid_values", [])
            if valid_values:
                total_checks += 1
                invalid_count = int((~df[col].isin(valid_values) & df[col].notna()).sum())
                if invalid_count == 0:
                    passed_checks += 1
                else:
                    issues.append({"column": col, "type": "invalid_values", "count": invalid_count})

        # 检查混合类型
        for col in df.columns:
            total_checks += 1
            types = set(df[col].dropna().apply(type).unique())
            if len(types) <= 1:
                passed_checks += 1
            else:
                issues.append({"column": col, "type": "mixed_types", "types": [t.__name__ for t in types]})

        score = round(passed_checks / total_checks * 100, 2) if total_checks else 100
        return score, {"total_checks": total_checks, "passed": passed_checks, "issues": issues}

    def _check_timeliness(self, df: pd.DataFrame, ts_column: str, max_age_hours: int) -> tuple[float, dict]:
        """时效性检查：数据是否在可接受的时间范围内。"""
        if not ts_column or ts_column not in df.columns:
            return 100.0, {"message": "未指定时间戳列"}

        now = pd.Timestamp.now()
        timestamps = pd.to_datetime(df[ts_column], errors="coerce")
        ages_hours = (now - timestamps).dt.total_seconds() / 3600
        within_threshold = int((ages_hours <= max_age_hours).sum())
        total = int(timestamps.notna().sum())
        score = round(within_threshold / total * 100, 2) if total else 100

        return score, {
            "max_age_hours": max_age_hours,
            "total_records": total,
            "within_threshold": within_threshold,
            "oldest_hours": round(float(ages_hours.max()), 2) if total else 0,
            "newest_hours": round(float(ages_hours.min()), 2) if total else 0,
        }

    def _check_accuracy(self, df: pd.DataFrame, rules: dict) -> tuple[float, dict]:
        """准确性检查：业务规则符合率。"""
        issues: list[dict] = []
        total = 0
        passed = 0

        for col, rule in rules.items():
            if col not in df.columns:
                continue
            min_val = rule.get("min")
            max_val = rule.get("max")
            if min_val is not None or max_val is not None:
                total += 1
                numeric = pd.to_numeric(df[col], errors="coerce")
                valid = numeric.notna()
                if min_val is not None:
                    valid &= numeric >= min_val
                if max_val is not None:
                    valid &= numeric <= max_val
                valid_count = int(valid.sum())
                if valid_count == len(df):
                    passed += 1
                else:
                    issues.append({"column": col, "type": "out_of_range", "invalid_count": len(df) - valid_count})

        score = round(passed / total * 100, 2) if total else 100
        return score, {"total_checks": total, "passed": passed, "issues": issues}

    def _column_quality(self, df: pd.DataFrame, col: str) -> dict:
        """单列质量概要。"""
        series = df[col]
        total = len(series)
        non_null = int(series.notna().sum())
        unique = int(series.nunique())
        result: dict[str, Any] = {
            "dtype": str(series.dtype),
            "non_null": non_null,
            "null_count": total - non_null,
            "null_rate": round((total - non_null) / total * 100, 2) if total else 0,
            "unique_count": unique,
            "unique_rate": round(unique / total * 100, 2) if total else 0,
        }
        if pd.api.types.is_numeric_dtype(series):
            result.update({
                "min": float(series.min()) if non_null else None,
                "max": float(series.max()) if non_null else None,
                "mean": round(float(series.mean()), 4) if non_null else None,
                "std": round(float(series.std()), 4) if non_null > 1 else None,
            })
        elif series.dtype == "object":
            result["avg_length"] = round(float(series.astype(str).str.len().mean()), 1) if non_null else None
            top_values = series.value_counts().head(5).to_dict()
            result["top_values"] = {str(k): int(v) for k, v in top_values.items()}
        return result
