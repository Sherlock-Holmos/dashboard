"""日志文件连接器 — 支持结构化日志（JSON Lines）和半结构化日志解析。"""

from __future__ import annotations

import gzip
import logging
import os
import re
from pathlib import Path
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import ConnectorError
from .base import BaseConnector

logger = logging.getLogger("etl.connector.log")

# 常见日志格式 regex
_DEFAULT_PATTERNS = {
    "common": r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) \S+" (?P<status>\d+) (?P<size>\d+)',
    "syslog": r'(?P<timestamp>\w+ \d+ [\d:]+) (?P<host>\S+) (?P<process>\S+): (?P<message>.*)',
    "audit": r'(?P<timestamp>[\d\-T:\.]+)\s+\[(?P<level>\w+)\]\s+(?P<module>\S+)\s+-\s+(?P<message>.*)',
}


class LogConnector(BaseConnector):
    """
    日志连接器 — 解析结构化/半结构化日志文件。

    配置 (config)::

        {
            "base_dir": "/var/log/audit",
            "encoding": "utf-8",
        }

    阶段配置 (stage_config)::

        {
            "file_path": "audit.log",
            "format": "jsonl",               # jsonl | regex | auto
            "regex_pattern": "...",           # format=regex 时使用
            "preset_pattern": "audit",        # 预置模式名
            "glob_pattern": "audit*.log",     # 批量读取
            "max_lines": 100000,             # 最大行数
            "filter_regex": "ERROR|WARN",    # 可选行级过滤
            "dataframe_key": "main",
        }
    """

    connector_type = "log"

    def __init__(self, config: dict[str, Any]):
        super().__init__(config)

    def connect(self) -> None:
        self._connected = True

    def extract(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        file_path = stage_config.get("file_path", "")
        glob_pattern = stage_config.get("glob_pattern", "")
        fmt = stage_config.get("format", "auto").lower()
        df_key = stage_config.get("dataframe_key", "main")
        base_dir = self.config.get("base_dir", "")
        max_lines = stage_config.get("max_lines", 100000)
        filter_regex = stage_config.get("filter_regex", "")

        paths: list[str] = []
        if glob_pattern:
            search_dir = Path(base_dir) if base_dir else Path(".")
            paths = [str(f) for f in sorted(search_dir.glob(glob_pattern))]
            if not paths:
                raise ConnectorError(f"未找到匹配日志文件: {glob_pattern}", source="log")
        elif file_path:
            full_path = os.path.join(base_dir, file_path) if base_dir else file_path
            if not os.path.isfile(full_path):
                raise ConnectorError(f"日志文件不存在: {full_path}", source="log")
            paths = [full_path]
        else:
            raise ConnectorError("未指定 file_path 或 glob_pattern", source="log")

        all_records: list[dict] = []
        for path in paths:
            records = self._parse_file(path, fmt, stage_config, max_lines - len(all_records), filter_regex)
            for r in records:
                r["_source_file"] = os.path.basename(path)
            all_records.extend(records)
            if len(all_records) >= max_lines:
                break

        df = pd.DataFrame(all_records[:max_lines])
        ctx.set_dataframe(df, df_key)
        ctx.use_dataframe(df_key)
        ctx.add_lineage(source=f"log:{file_path or glob_pattern}", target=df_key)
        logger.info("日志提取完成: %d 条记录 (来自 %d 个文件)", len(df), len(paths))
        return ctx

    def _parse_file(
        self, path: str, fmt: str, stage_config: dict, remaining: int, filter_regex: str
    ) -> list[dict]:
        encoding = self.config.get("encoding", "utf-8")
        lines = _read_lines(path, encoding, remaining)

        if filter_regex:
            pattern = re.compile(filter_regex)
            lines = [ln for ln in lines if pattern.search(ln)]

        if fmt == "auto":
            fmt = "jsonl" if lines and lines[0].strip().startswith("{") else "regex"

        if fmt == "jsonl":
            return self._parse_jsonl(lines)
        else:
            regex_str = stage_config.get("regex_pattern", "")
            if not regex_str:
                preset = stage_config.get("preset_pattern", "audit")
                regex_str = _DEFAULT_PATTERNS.get(preset, _DEFAULT_PATTERNS["audit"])
            return self._parse_regex(lines, regex_str)

    def _parse_jsonl(self, lines: list[str]) -> list[dict]:
        import json
        records = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return records

    def _parse_regex(self, lines: list[str], pattern: str) -> list[dict]:
        compiled = re.compile(pattern)
        records = []
        for line in lines:
            match = compiled.search(line)
            if match:
                records.append(match.groupdict())
            else:
                records.append({"raw": line.strip()})
        return records

    def test_connection(self) -> dict[str, Any]:
        base_dir = self.config.get("base_dir", "")
        if base_dir:
            exists = os.path.isdir(base_dir)
            return {"success": exists, "message": f"目录 {'存在' if exists else '不存在'}: {base_dir}"}
        return {"success": True, "message": "日志连接器就绪"}


def _read_lines(path: str, encoding: str, max_lines: int) -> list[str]:
    """读取文件行，支持 .gz 压缩。"""
    opener = gzip.open if path.endswith(".gz") else open
    lines: list[str] = []
    with opener(path, "rt", encoding=encoding) as fh:  # type: ignore[call-overload]
        for line in fh:
            lines.append(line)
            if len(lines) >= max_lines:
                break
    return lines
