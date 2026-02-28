"""文件加载器 — 将数据输出为 CSV、JSON、Excel、Parquet 等格式。"""

from __future__ import annotations

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import LoadError
from .base import BaseLoader

logger = logging.getLogger("etl.loader.file")


class FileLoader(BaseLoader):
    """
    文件加载器。

    配置 (config)::

        {
            "output_dir": "/data/output",
            "encoding": "utf-8",
        }

    阶段配置 (stage_config)::

        {
            "file_name": "audit_report_{date}.csv",      # 支持 {date}, {timestamp} 占位符
            "format": "csv",                              # csv | json | excel | parquet
            "write_options": {                            # 额外参数传给 pandas
                "sep": ",",
                "sheet_name": "Sheet1",
            },
            "dataframe_key": "main",
            "partition_by": "department",                 # 可选：按列分区输出
        }
    """

    loader_type = "file"

    def load(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        output_dir = self.config.get("output_dir", "./output")
        encoding = self.config.get("encoding", "utf-8")

        file_name = stage_config.get("file_name", "output.csv")
        fmt = stage_config.get("format", "csv").lower()
        write_options = stage_config.get("write_options", {})
        df_key = stage_config.get("dataframe_key", "main")
        partition_by = stage_config.get("partition_by", "")

        df = ctx.get_dataframe(df_key)
        if df.empty:
            logger.warning("数据为空，跳过文件输出")
            return ctx

        # 替换文件名占位符
        now = datetime.now()
        file_name = file_name.replace("{date}", now.strftime("%Y%m%d"))
        file_name = file_name.replace("{timestamp}", now.strftime("%Y%m%d_%H%M%S"))
        file_name = file_name.replace("{pipeline_id}", ctx.pipeline_id)

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        try:
            if partition_by and partition_by in df.columns:
                self._write_partitioned(df, output_dir, file_name, fmt, encoding, partition_by, write_options)
            else:
                full_path = os.path.join(output_dir, file_name)
                self._write_single(df, full_path, fmt, encoding, write_options)
                logger.info("文件输出完成: %s (%d 行)", full_path, len(df))

            ctx.add_lineage(source=df_key, target=f"file:{file_name}", transform=f"export({fmt})")
            return ctx

        except Exception as exc:
            raise LoadError(f"文件输出失败: {exc}", target=file_name) from exc

    def _write_single(
        self, df: pd.DataFrame, path: str, fmt: str, encoding: str, options: dict
    ) -> None:
        if fmt == "csv":
            df.to_csv(path, index=False, encoding=encoding, **options)
        elif fmt == "json":
            orient = options.pop("orient", "records")
            df.to_json(path, orient=orient, force_ascii=False, indent=2, **options)
        elif fmt in ("excel", "xlsx"):
            sheet = options.pop("sheet_name", "Sheet1")
            df.to_excel(path, index=False, sheet_name=sheet, **options)
        elif fmt == "parquet":
            df.to_parquet(path, index=False, **options)
        else:
            raise LoadError(f"不支持的输出格式: {fmt}", target=path)

    def _write_partitioned(
        self, df: pd.DataFrame, output_dir: str, file_name: str,
        fmt: str, encoding: str, partition_col: str, options: dict,
    ) -> None:
        """按分区列分别输出文件。"""
        for partition_val, group_df in df.groupby(partition_col):
            partition_dir = os.path.join(output_dir, f"{partition_col}={partition_val}")
            os.makedirs(partition_dir, exist_ok=True)
            path = os.path.join(partition_dir, file_name)
            self._write_single(group_df, path, fmt, encoding, options.copy())
            logger.debug("分区输出: %s (%d 行)", path, len(group_df))
        logger.info("分区文件输出完成: %d 个分区", df[partition_col].nunique())
