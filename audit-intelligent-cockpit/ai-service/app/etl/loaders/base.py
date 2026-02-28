"""加载器基类 — 定义所有 Load 阶段的统一接口。"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

import pandas as pd

from ..context import PipelineContext

logger = logging.getLogger("etl.loader")


class BaseLoader(ABC):
    """数据加载器基类。"""

    loader_type: str = "base"

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    @abstractmethod
    def load(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        """将 ctx.df 中的数据写入目标存储。"""

    def close(self) -> None:
        """释放资源。"""
