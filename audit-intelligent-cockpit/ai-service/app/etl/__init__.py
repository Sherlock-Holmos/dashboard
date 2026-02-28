"""
审计智能驾驶舱 - 企业级ETL数据融合框架

提供完整的 Extract-Transform-Load 管道能力：
- 多源数据连接器（数据库、API、文件、日志）
- 可插拔数据转换器（清洗、映射、聚合、校验、富化）
- 多目标数据加载器（数据库、文件）
- 数据质量检查与剖析
- 管道调度与监控
- 预置审计业务管道
"""

from .engine import ETLEngine  # noqa: F401
from .pipeline import Pipeline, PipelineStage  # noqa: F401
from .context import PipelineContext  # noqa: F401
from .registry import ComponentRegistry  # noqa: F401
from .exceptions import (  # noqa: F401
    ETLError,
    ConnectorError,
    TransformError,
    LoadError,
    ValidationError,
    PipelineError,
    SchedulerError,
)

__version__ = "1.0.0"
