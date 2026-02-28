"""ETL 异常体系 — 提供细粒度的错误分类，便于监控和重试决策。"""

from __future__ import annotations
from typing import Any, Optional


class ETLError(Exception):
    """所有 ETL 异常的基类。"""

    def __init__(self, message: str, *, code: str = "ETL_ERROR", details: Optional[dict[str, Any]] = None):
        super().__init__(message)
        self.code = code
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        return {"code": self.code, "message": str(self), "details": self.details}


class ConnectorError(ETLError):
    """数据源连接/提取阶段异常。"""

    def __init__(self, message: str, *, source: str = "", **kwargs: Any):
        super().__init__(message, code="CONNECTOR_ERROR", **kwargs)
        self.details["source"] = source


class TransformError(ETLError):
    """数据转换阶段异常。"""

    def __init__(self, message: str, *, transformer: str = "", **kwargs: Any):
        super().__init__(message, code="TRANSFORM_ERROR", **kwargs)
        self.details["transformer"] = transformer


class LoadError(ETLError):
    """数据加载阶段异常。"""

    def __init__(self, message: str, *, target: str = "", **kwargs: Any):
        super().__init__(message, code="LOAD_ERROR", **kwargs)
        self.details["target"] = target


class ValidationError(ETLError):
    """数据质量校验失败。"""

    def __init__(self, message: str, *, failures: list[dict[str, Any]] | None = None, **kwargs: Any):
        super().__init__(message, code="VALIDATION_ERROR", **kwargs)
        self.details["failures"] = failures or []


class PipelineError(ETLError):
    """管道编排/执行异常。"""

    def __init__(self, message: str, *, pipeline_id: str = "", stage: str = "", **kwargs: Any):
        super().__init__(message, code="PIPELINE_ERROR", **kwargs)
        self.details["pipeline_id"] = pipeline_id
        self.details["stage"] = stage


class SchedulerError(ETLError):
    """调度器异常。"""

    def __init__(self, message: str, **kwargs: Any):
        super().__init__(message, code="SCHEDULER_ERROR", **kwargs)


class RetryableError(ETLError):
    """可重试的瞬态错误（网络超时、连接中断等）。"""

    def __init__(self, message: str, *, max_retries: int = 3, **kwargs: Any):
        super().__init__(message, code="RETRYABLE_ERROR", **kwargs)
        self.details["max_retries"] = max_retries
