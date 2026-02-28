"""转换器基类 — 定义所有 Transform 阶段的统一接口。"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

import pandas as pd

from ..context import PipelineContext

logger = logging.getLogger("etl.transformer")


class BaseTransformer(ABC):
    """
    数据转换器基类。

    所有转换器实现 transform(ctx, stage_config) -> ctx 方法，
    在 ctx.df 上做就地或替换式的数据转换。
    """

    transformer_type: str = "base"

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    @abstractmethod
    def transform(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        """执行数据转换，修改 ctx.df 后返回 ctx。"""

    def _log_transform(self, name: str, before: int, after: int) -> None:
        dropped = before - after
        if dropped > 0:
            logger.info("转换 [%s]: %d → %d 行 (丢弃 %d)", name, before, after, dropped)
        else:
            logger.info("转换 [%s]: %d 行", name, after)
