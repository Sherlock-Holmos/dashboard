"""作业管理器 — 管理 ETL 作业记录、状态追踪。"""

from __future__ import annotations

import logging
import uuid
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Optional

logger = logging.getLogger("etl.job_manager")

_MAX_RECORDS = 500


class JobStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class JobRecord:
    """ETL 作业记录。"""

    job_id: str
    pipeline_id: str
    pipeline_name: str = ""
    status: JobStatus = JobStatus.PENDING
    trigger: str = "manual"        # manual | schedule | api
    params: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    duration_sec: float = 0.0
    rows_processed: int = 0
    error_message: str = ""
    run_summary: dict[str, Any] = field(default_factory=dict)

    def mark_running(self) -> None:
        self.status = JobStatus.RUNNING
        self.started_at = datetime.now()

    def mark_success(self, summary: dict[str, Any] | None = None) -> None:
        self.status = JobStatus.SUCCESS
        self.finished_at = datetime.now()
        if self.started_at:
            self.duration_sec = round((self.finished_at - self.started_at).total_seconds(), 2)
        if summary:
            self.run_summary = summary
            self.rows_processed = summary.get("total_rows_out", 0)

    def mark_failed(self, error: str) -> None:
        self.status = JobStatus.FAILED
        self.finished_at = datetime.now()
        self.error_message = error
        if self.started_at:
            self.duration_sec = round((self.finished_at - self.started_at).total_seconds(), 2)

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "pipeline_id": self.pipeline_id,
            "pipeline_name": self.pipeline_name,
            "status": self.status.value,
            "trigger": self.trigger,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "duration_sec": self.duration_sec,
            "rows_processed": self.rows_processed,
            "error_message": self.error_message,
            "params": self.params,
        }


class JobManager:
    """
    作业管理器 — 创建、追踪和查询 ETL 作业。

    用法::

        manager = JobManager()
        job = manager.create_job("audit_sync", trigger="schedule")
        job.mark_running()
        # ... 执行 ...
        job.mark_success(summary)
    """

    def __init__(self) -> None:
        self._records: OrderedDict[str, JobRecord] = OrderedDict()

    def create_job(
        self, pipeline_id: str, pipeline_name: str = "",
        trigger: str = "manual", params: dict[str, Any] | None = None,
    ) -> JobRecord:
        job_id = f"job-{uuid.uuid4().hex[:12]}"
        record = JobRecord(
            job_id=job_id,
            pipeline_id=pipeline_id,
            pipeline_name=pipeline_name,
            trigger=trigger,
            params=params or {},
        )
        self._records[job_id] = record

        # 清理旧记录
        while len(self._records) > _MAX_RECORDS:
            self._records.popitem(last=False)

        logger.info("创建作业: %s (pipeline=%s, trigger=%s)", job_id, pipeline_id, trigger)
        return record

    def get_job(self, job_id: str) -> JobRecord | None:
        return self._records.get(job_id)

    def list_jobs(
        self,
        pipeline_id: str | None = None,
        status: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        records = list(self._records.values())
        if pipeline_id:
            records = [r for r in records if r.pipeline_id == pipeline_id]
        if status:
            records = [r for r in records if r.status.value == status]
        return [r.to_dict() for r in records[-limit:]]

    def get_statistics(self) -> dict[str, Any]:
        """作业统计概要。"""
        records = list(self._records.values())
        total = len(records)
        status_counts = {}
        for r in records:
            status_counts[r.status.value] = status_counts.get(r.status.value, 0) + 1

        successful = [r for r in records if r.status == JobStatus.SUCCESS]
        avg_duration = (
            round(sum(r.duration_sec for r in successful) / len(successful), 2) if successful else 0
        )
        total_rows = sum(r.rows_processed for r in successful)

        return {
            "total_jobs": total,
            "status_counts": status_counts,
            "success_rate": round(len(successful) / total * 100, 2) if total else 0,
            "avg_duration_sec": avg_duration,
            "total_rows_processed": total_rows,
            "last_job": records[-1].to_dict() if records else None,
        }
