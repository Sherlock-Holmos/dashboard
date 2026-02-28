"""文件连接器 — 支持 CSV、Excel、JSON、Parquet 等文件格式。"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import ConnectorError
from .base import BaseConnector

logger = logging.getLogger("etl.connector.file")

_SUPPORTED_FORMATS = {"csv", "excel", "xlsx", "xls", "json", "parquet", "feather"}


class FileConnector(BaseConnector):
    """
    文件连接器 — 从本地或网络文件中提取数据。

    配置 (config)::

        {
            "base_dir": "/data/input",        # 基础目录
            "encoding": "utf-8",
        }

    阶段配置 (stage_config)::

        {
            "file_path": "audit_export_2025.csv",    # 相对或绝对路径
            "format": "csv",                          # csv | excel | json | parquet | feather
            "read_options": {                         # 传给 pandas 的额外参数
                "sep": ",",
                "dtype": {"id": "int64"},
                "sheet_name": "Sheet1",
            },
            "glob_pattern": "*.csv",                  # 可选：批量读取匹配的文件
            "dataframe_key": "main",
        }
    """

    connector_type = "file"

    def __init__(self, config: dict[str, Any]):
        super().__init__(config)

    def connect(self) -> None:
        base_dir = self.config.get("base_dir", "")
        if base_dir and not os.path.isdir(base_dir):
            logger.warning("基础目录不存在，将在读取时创建: %s", base_dir)
        self._connected = True

    def extract(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        file_path = stage_config.get("file_path", "")
        glob_pattern = stage_config.get("glob_pattern", "")
        fmt = stage_config.get("format", "").lower()
        read_options = stage_config.get("read_options", {})
        df_key = stage_config.get("dataframe_key", "main")
        encoding = self.config.get("encoding", "utf-8")

        base_dir = self.config.get("base_dir", "")

        if glob_pattern:
            # 批量读取
            search_dir = Path(base_dir) if base_dir else Path(".")
            files = sorted(search_dir.glob(glob_pattern))
            if not files:
                raise ConnectorError(f"未找到匹配文件: {glob_pattern}", source="file")
            dfs = []
            for fp in files:
                _fmt = fmt or _infer_format(str(fp))
                df = self._read_single(str(fp), _fmt, encoding, read_options)
                df["_source_file"] = fp.name
                dfs.append(df)
                logger.debug("读取文件: %s (%d 行)", fp.name, len(df))
            df = pd.concat(dfs, ignore_index=True)
        elif file_path:
            full_path = os.path.join(base_dir, file_path) if base_dir else file_path
            if not os.path.isfile(full_path):
                raise ConnectorError(f"文件不存在: {full_path}", source="file")
            _fmt = fmt or _infer_format(full_path)
            df = self._read_single(full_path, _fmt, encoding, read_options)
        else:
            raise ConnectorError("未指定 file_path 或 glob_pattern", source="file")

        ctx.set_dataframe(df, df_key)
        ctx.use_dataframe(df_key)
        ctx.add_lineage(source=f"file:{file_path or glob_pattern}", target=df_key, columns=list(df.columns))
        logger.info("文件提取完成: %d 行 x %d 列", len(df), len(df.columns))
        return ctx

    def _read_single(self, path: str, fmt: str, encoding: str, options: dict[str, Any]) -> pd.DataFrame:
        try:
            if fmt == "csv":
                return pd.read_csv(path, encoding=encoding, **options)
            elif fmt in ("excel", "xlsx", "xls"):
                return pd.read_excel(path, **options)
            elif fmt == "json":
                orient = options.pop("orient", "records")
                return pd.read_json(path, orient=orient, encoding=encoding, **options)
            elif fmt == "parquet":
                return pd.read_parquet(path, **options)
            elif fmt == "feather":
                return pd.read_feather(path, **options)
            else:
                raise ConnectorError(f"不支持的文件格式: {fmt}，支持: {_SUPPORTED_FORMATS}", source="file")
        except ConnectorError:
            raise
        except Exception as exc:
            raise ConnectorError(f"文件读取失败 [{path}]: {exc}", source="file") from exc

    def test_connection(self) -> dict[str, Any]:
        base_dir = self.config.get("base_dir", "")
        if base_dir:
            exists = os.path.isdir(base_dir)
            return {
                "success": exists,
                "message": f"目录 {'存在' if exists else '不存在'}: {base_dir}",
            }
        return {"success": True, "message": "文件连接器就绪"}


def _infer_format(path: str) -> str:
    """从文件扩展名推断格式。"""
    ext = Path(path).suffix.lower().lstrip(".")
    mapping = {"xlsx": "excel", "xls": "excel"}
    return mapping.get(ext, ext)
