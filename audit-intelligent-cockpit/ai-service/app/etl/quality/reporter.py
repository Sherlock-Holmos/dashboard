"""质量报告生成器 — 生成可读的数据质量报告。"""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime
from typing import Any

logger = logging.getLogger("etl.quality.reporter")


class QualityReporter:
    """
    质量报告生成器 — 将质量检查结果格式化为可读报告。

    用法::

        reporter = QualityReporter()
        report_html = reporter.generate(quality_data, format="json")
    """

    def generate(self, quality_data: dict[str, Any], fmt: str = "json", output_path: str = "") -> str:
        """
        生成质量报告。

        Args:
            quality_data: 质量检查结果字典
            fmt: 输出格式 (json | text | markdown)
            output_path: 可选输出文件路径

        Returns:
            格式化的报告文本
        """
        if fmt == "json":
            content = json.dumps(quality_data, ensure_ascii=False, indent=2, default=str)
        elif fmt == "text":
            content = self._to_text(quality_data)
        elif fmt == "markdown":
            content = self._to_markdown(quality_data)
        else:
            content = json.dumps(quality_data, ensure_ascii=False, indent=2, default=str)

        if output_path:
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info("质量报告已输出: %s", output_path)

        return content

    def _to_text(self, data: dict) -> str:
        lines = [
            "=" * 60,
            "数据质量评估报告",
            f"评估时间: {data.get('checked_at', '')}",
            f"数据规模: {data.get('total_rows', 0)} 行 x {data.get('total_columns', 0)} 列",
            f"综合得分: {data.get('overall_score', 0):.1f}%",
            f"质量等级: {data.get('quality_level', '')}",
            "=" * 60,
        ]

        dims = data.get("dimensions", {})
        for dim_name, dim_data in dims.items():
            score = dim_data.get("score", 0)
            lines.append(f"\n  {dim_name}: {score:.1f}%")
            details = dim_data.get("details", {})
            for key, val in details.items():
                if not isinstance(val, (dict, list)):
                    lines.append(f"    - {key}: {val}")

        return "\n".join(lines)

    def _to_markdown(self, data: dict) -> str:
        lines = [
            "# 数据质量评估报告",
            "",
            f"**评估时间**: {data.get('checked_at', '')}",
            f"**数据规模**: {data.get('total_rows', 0)} 行 × {data.get('total_columns', 0)} 列",
            f"**综合得分**: {data.get('overall_score', 0):.1f}%",
            f"**质量等级**: {data.get('quality_level', '')}",
            "",
            "## 各维度评分",
            "",
            "| 维度 | 得分 |",
            "|------|------|",
        ]

        dims = data.get("dimensions", {})
        dim_names = {
            "completeness": "完整性",
            "uniqueness": "唯一性",
            "consistency": "一致性",
            "timeliness": "时效性",
            "accuracy": "准确性",
        }
        for dim_key, dim_data in dims.items():
            name = dim_names.get(dim_key, dim_key)
            score = dim_data.get("score", 0)
            lines.append(f"| {name} | {score:.1f}% |")

        # 列级摘要
        col_details = data.get("column_details", {})
        if col_details:
            lines.extend([
                "",
                "## 列级质量",
                "",
                "| 列名 | 类型 | 非空率 | 唯一值 |",
                "|------|------|--------|--------|",
            ])
            for col, detail in col_details.items():
                dtype = detail.get("dtype", "")
                null_rate = detail.get("null_rate", 0)
                non_null_rate = round(100 - null_rate, 1)
                unique = detail.get("unique_count", 0)
                lines.append(f"| {col} | {dtype} | {non_null_rate}% | {unique} |")

        return "\n".join(lines)
