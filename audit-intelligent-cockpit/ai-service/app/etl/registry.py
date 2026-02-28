"""组件注册表 — 管理所有可插拔的连接器、转换器、加载器组件。"""

from __future__ import annotations

import logging
from typing import Any, Type

logger = logging.getLogger("etl.registry")


class ComponentRegistry:
    """
    全局组件注册表，支持按类型 + 名称注册和检索 ETL 组件。

    用法::

        registry = ComponentRegistry()
        registry.register("connector", "database", DatabaseConnector)
        cls = registry.get("connector", "database")
        instance = cls(config)
    """

    _instance: ComponentRegistry | None = None

    def __new__(cls) -> ComponentRegistry:
        """单例模式，确保全局唯一注册表。"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._components: dict[str, dict[str, Type]] = {
                "connector": {},
                "transformer": {},
                "loader": {},
                "quality_checker": {},
            }
            cls._instance._initialized = False
        return cls._instance

    def register(self, component_type: str, name: str, cls_ref: Type) -> None:
        """注册一个组件类。"""
        if component_type not in self._components:
            self._components[component_type] = {}
        self._components[component_type][name] = cls_ref
        logger.debug("注册组件: %s/%s -> %s", component_type, name, cls_ref.__name__)

    def get(self, component_type: str, name: str) -> Type:
        """获取已注册组件类，不存在则抛出 KeyError。"""
        bucket = self._components.get(component_type, {})
        if name not in bucket:
            available = list(bucket.keys())
            raise KeyError(
                f"未注册的组件 {component_type}/{name}，可用组件: {available}"
            )
        return bucket[name]

    def list_components(self, component_type: str | None = None) -> dict[str, list[str]]:
        """列出所有已注册组件。"""
        if component_type:
            return {component_type: list(self._components.get(component_type, {}).keys())}
        return {k: list(v.keys()) for k, v in self._components.items()}

    def has(self, component_type: str, name: str) -> bool:
        return name in self._components.get(component_type, {})

    def create(self, component_type: str, name: str, config: dict[str, Any] | None = None) -> Any:
        """工厂方法：获取类并实例化。"""
        cls_ref = self.get(component_type, name)
        return cls_ref(config or {})

    def auto_register(self) -> None:
        """自动注册所有内置组件（延迟导入避免循环）。"""
        if self._initialized:
            return
        self._initialized = True

        # ── 连接器 ──
        from .connectors.database_connector import DatabaseConnector
        from .connectors.api_connector import APIConnector
        from .connectors.file_connector import FileConnector
        from .connectors.log_connector import LogConnector

        self.register("connector", "database", DatabaseConnector)
        self.register("connector", "api", APIConnector)
        self.register("connector", "file", FileConnector)
        self.register("connector", "log", LogConnector)

        # ── 转换器 ──
        from .transformers.cleaner import DataCleaner
        from .transformers.mapper import FieldMapper
        from .transformers.aggregator import DataAggregator
        from .transformers.validator import DataValidator
        from .transformers.enricher import DataEnricher

        self.register("transformer", "cleaner", DataCleaner)
        self.register("transformer", "mapper", FieldMapper)
        self.register("transformer", "aggregator", DataAggregator)
        self.register("transformer", "validator", DataValidator)
        self.register("transformer", "enricher", DataEnricher)

        # ── 加载器 ──
        from .loaders.database_loader import DatabaseLoader
        from .loaders.file_loader import FileLoader

        self.register("loader", "database", DatabaseLoader)
        self.register("loader", "file", FileLoader)

        # ── 质量检查器 ──
        from .quality.checker import DataQualityChecker

        self.register("quality_checker", "default", DataQualityChecker)

        logger.info("ETL 组件自动注册完成: %s", self.list_components())

    @classmethod
    def reset(cls) -> None:
        """重置单例（测试用）。"""
        cls._instance = None
