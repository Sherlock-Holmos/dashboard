"""管道执行上下文 — 在管道各阶段之间传递状态、指标和元数据。"""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional

import pandas as pd

logger = logging.getLogger("etl.context")


class StageStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class StageMetrics:
    """单阶段执行指标。"""

    stage_name: str
    status: StageStatus = StageStatus.PENDING
    rows_in: int = 0
    rows_out: int = 0
    rows_dropped: int = 0
    rows_error: int = 0
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    duration_ms: float = 0.0
    error_message: str = ""
    extra: dict[str, Any] = field(default_factory=dict)

    def mark_start(self) -> None:
        self.status = StageStatus.RUNNING
        self.started_at = datetime.now()
        self._t0 = time.perf_counter()

    def mark_success(self, rows_out: int = 0) -> None:
        self.status = StageStatus.SUCCESS
        self.rows_out = rows_out
        self._finish()

    def mark_failed(self, error: str) -> None:
        self.status = StageStatus.FAILED
        self.error_message = error
        self._finish()

    def _finish(self) -> None:
        self.finished_at = datetime.now()
        if hasattr(self, "_t0"):
            self.duration_ms = round((time.perf_counter() - self._t0) * 1000, 2)

    def to_dict(self) -> dict[str, Any]:
        return {
            "stage_name": self.stage_name,
            "status": self.status.value,
            "rows_in": self.rows_in,
            "rows_out": self.rows_out,
            "rows_dropped": self.rows_dropped,
            "rows_error": self.rows_error,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "duration_ms": self.duration_ms,
            "error_message": self.error_message,
            "extra": self.extra,
        }


class PipelineContext:
    """
    管道执行上下文 — 在 Extract → Transform → Load 各阶段之间传递数据与元数据。

    特性：
    - 统一的 DataFrame 数据载体
    - 阶段级别的指标收集
    - 参数 / 变量注入
    - 数据血缘追踪
    - 错误记录
    """

    def __init__(
        self,
        pipeline_id: str = "",
        pipeline_name: str = "",
        run_id: str = "",
        params: dict[str, Any] | None = None,
    ):
        self.pipeline_id = pipeline_id or str(uuid.uuid4())[:8]
        self.pipeline_name = pipeline_name
        self.run_id = run_id or str(uuid.uuid4())
        self.params = params or {}

        # 主数据流
        self._dataframes: dict[str, pd.DataFrame] = {}
        self._current_key: str = "main"

        # 指标
        self._stage_metrics: list[StageMetrics] = []
        self._started_at: Optional[datetime] = None
        self._finished_at: Optional[datetime] = None
        self._status: StageStatus = StageStatus.PENDING

        # 错误收集
        self._errors: list[dict[str, Any]] = []
        # 数据血缘
        self._lineage: list[dict[str, Any]] = []

    # ── 数据操作 ──

    @property
    def df(self) -> pd.DataFrame:
        """获取当前主数据流。"""
        return self._dataframes.get(self._current_key, pd.DataFrame())

    @df.setter
    def df(self, value: pd.DataFrame) -> None:
        self._dataframes[self._current_key] = value

    def get_dataframe(self, key: str = "main") -> pd.DataFrame:
        return self._dataframes.get(key, pd.DataFrame())

    def set_dataframe(self, df: pd.DataFrame, key: str = "main") -> None:
        self._dataframes[key] = df

    def use_dataframe(self, key: str) -> "PipelineContext":
        """切换当前操作的数据流。"""
        self._current_key = key
        return self

    @property
    def row_count(self) -> int:
        return len(self.df) if not self.df.empty else 0

    # ── 指标 ──

    def create_stage_metrics(self, stage_name: str) -> StageMetrics:
        metrics = StageMetrics(stage_name=stage_name)
        self._stage_metrics.append(metrics)
        return metrics

    @property
    def stage_metrics(self) -> list[StageMetrics]:
        return self._stage_metrics

    # ── 管道生命周期 ──

    def mark_pipeline_start(self) -> None:
        self._started_at = datetime.now()
        self._status = StageStatus.RUNNING
        logger.info("Pipeline [%s] run=%s 开始执行", self.pipeline_name, self.run_id[:8])

    def mark_pipeline_success(self) -> None:
        self._finished_at = datetime.now()
        self._status = StageStatus.SUCCESS
        logger.info(
            "Pipeline [%s] run=%s 执行成功, 耗时 %.1fs",
            self.pipeline_name,
            self.run_id[:8],
            self.total_duration_sec,
        )

    def mark_pipeline_failed(self, error: str) -> None:
        self._finished_at = datetime.now()
        self._status = StageStatus.FAILED
        self._errors.append({"level": "pipeline", "message": error, "time": datetime.now().isoformat()})
        logger.error("Pipeline [%s] run=%s 执行失败: %s", self.pipeline_name, self.run_id[:8], error)

    @property
    def status(self) -> StageStatus:
        return self._status

    @property
    def total_duration_sec(self) -> float:
        if self._started_at and self._finished_at:
            return round((self._finished_at - self._started_at).total_seconds(), 2)
        return 0.0

    # ── 错误 ──

    def add_error(self, stage: str, message: str, row_index: int | None = None) -> None:
        self._errors.append(
            {"stage": stage, "message": message, "row_index": row_index, "time": datetime.now().isoformat()}
        )

    @property
    def errors(self) -> list[dict[str, Any]]:
        return self._errors

    @property
    def has_errors(self) -> bool:
        return len(self._errors) > 0

    # ── 血缘 ──

    def add_lineage(self, source: str, target: str, transform: str = "", columns: list[str] | None = None) -> None:
        self._lineage.append(
            {"source": source, "target": target, "transform": transform, "columns": columns or []}
        )

    @property
    def lineage(self) -> list[dict[str, Any]]:
        return self._lineage

    # ── 汇总 ──

    def summary(self) -> dict[str, Any]:
        total_rows_in = sum(m.rows_in for m in self._stage_metrics)
        total_rows_out = sum(m.rows_out for m in self._stage_metrics)
        return {
            "pipeline_id": self.pipeline_id,
            "pipeline_name": self.pipeline_name,
            "run_id": self.run_id,
            "status": self._status.value,
            "started_at": self._started_at.isoformat() if self._started_at else None,
            "finished_at": self._finished_at.isoformat() if self._finished_at else None,
            "duration_sec": self.total_duration_sec,
            "total_rows_in": total_rows_in,
            "total_rows_out": total_rows_out,
            "stages": [m.to_dict() for m in self._stage_metrics],
            "errors": self._errors[:50],  # 限制错误数量
            "lineage": self._lineage,
            "params": self.params,
        }
