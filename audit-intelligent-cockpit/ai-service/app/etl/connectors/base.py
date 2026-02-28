"""连接器基类 — 定义所有数据源连接器的统一接口。"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

import pandas as pd

from ..context import PipelineContext
from ..exceptions import ConnectorError

logger = logging.getLogger("etl.connector")


class BaseConnector(ABC):
    """
    数据源连接器基类。

    所有连接器必须实现：
    - extract(): 从源系统提取数据并写入 PipelineContext.df
    - test_connection(): 测试连接是否可用

    生命周期：
    1. __init__(config) — 接收配置
    2. connect() — 建立连接
    3. extract(ctx, stage_config) — 提取数据
    4. close() — 释放资源
    """

    connector_type: str = "base"

    def __init__(self, config: dict[str, Any]):
        self.config = config
        self._connected = False

    @abstractmethod
    def connect(self) -> None:
        """建立与数据源的连接。"""

    @abstractmethod
    def extract(self, ctx: PipelineContext, stage_config: dict[str, Any]) -> PipelineContext:
        """从数据源提取数据到 ctx.df。"""

    @abstractmethod
    def test_connection(self) -> dict[str, Any]:
        """测试连接可用性，返回 {"success": bool, "message": str, ...}。"""

    def close(self) -> None:
        """释放连接资源（默认空实现）。"""
        self._connected = False

    def __enter__(self) -> "BaseConnector":
        self.connect()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()
