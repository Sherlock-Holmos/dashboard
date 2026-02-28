"""ETL 调度器 — 支持 cron 表达式和间隔调度。"""

from __future__ import annotations

import logging
import threading
import time
from datetime import datetime, timedelta
from typing import Any, Callable

logger = logging.getLogger("etl.scheduler")


class ScheduleEntry:
    """调度条目。"""

    def __init__(
        self,
        job_id: str,
        pipeline_id: str,
        schedule_type: str,       # interval | cron | once
        interval_seconds: int = 0,
        cron_expression: str = "",
        params: dict[str, Any] | None = None,
        enabled: bool = True,
    ):
        self.job_id = job_id
        self.pipeline_id = pipeline_id
        self.schedule_type = schedule_type
        self.interval_seconds = interval_seconds
        self.cron_expression = cron_expression
        self.params = params or {}
        self.enabled = enabled
        self.last_run: datetime | None = None
        self.next_run: datetime | None = None
        self.run_count: int = 0

    def compute_next_run(self) -> datetime | None:
        if self.schedule_type == "interval" and self.interval_seconds > 0:
            base = self.last_run or datetime.now()
            self.next_run = base + timedelta(seconds=self.interval_seconds)
            return self.next_run
        elif self.schedule_type == "cron" and self.cron_expression:
            self.next_run = _next_cron_time(self.cron_expression)
            return self.next_run
        elif self.schedule_type == "once":
            if self.run_count == 0:
                self.next_run = datetime.now()
                return self.next_run
            self.next_run = None
            return None
        return None

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "pipeline_id": self.pipeline_id,
            "schedule_type": self.schedule_type,
            "interval_seconds": self.interval_seconds,
            "cron_expression": self.cron_expression,
            "enabled": self.enabled,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "next_run": self.next_run.isoformat() if self.next_run else None,
            "run_count": self.run_count,
        }


class ETLScheduler:
    """
    ETL 调度器 — 管理管道定时执行。

    用法::

        scheduler = ETLScheduler(engine)
        scheduler.add_schedule(ScheduleEntry(
            job_id="sync_daily",
            pipeline_id="audit_data_sync",
            schedule_type="interval",
            interval_seconds=3600,
        ))
        scheduler.start()
    """

    def __init__(self, run_callback: Callable[[str, dict], Any]) -> None:
        """
        Args:
            run_callback: 执行管道的回调函数，签名: (pipeline_id, params) -> Any
        """
        self._run_callback = run_callback
        self._schedules: dict[str, ScheduleEntry] = {}
        self._thread: threading.Thread | None = None
        self._running = False
        self._lock = threading.Lock()
        self._check_interval = 10  # 秒

    def add_schedule(self, entry: ScheduleEntry) -> None:
        with self._lock:
            entry.compute_next_run()
            self._schedules[entry.job_id] = entry
            logger.info(
                "添加调度: %s -> pipeline=%s, type=%s, next_run=%s",
                entry.job_id, entry.pipeline_id, entry.schedule_type,
                entry.next_run.isoformat() if entry.next_run else "无",
            )

    def remove_schedule(self, job_id: str) -> None:
        with self._lock:
            self._schedules.pop(job_id, None)

    def enable_schedule(self, job_id: str, enabled: bool = True) -> None:
        with self._lock:
            entry = self._schedules.get(job_id)
            if entry:
                entry.enabled = enabled

    def list_schedules(self) -> list[dict[str, Any]]:
        with self._lock:
            return [e.to_dict() for e in self._schedules.values()]

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True, name="etl-scheduler")
        self._thread.start()
        logger.info("ETL 调度器已启动 (检查间隔=%ds)", self._check_interval)

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=30)
        logger.info("ETL 调度器已停止")

    @property
    def is_running(self) -> bool:
        return self._running

    def _loop(self) -> None:
        while self._running:
            self._tick()
            time.sleep(self._check_interval)

    def _tick(self) -> None:
        now = datetime.now()
        with self._lock:
            due_entries = [
                e for e in self._schedules.values()
                if e.enabled and e.next_run and e.next_run <= now
            ]

        for entry in due_entries:
            try:
                logger.info("触发调度任务: %s (pipeline=%s)", entry.job_id, entry.pipeline_id)
                self._run_callback(entry.pipeline_id, entry.params)
                entry.last_run = datetime.now()
                entry.run_count += 1
                entry.compute_next_run()
            except Exception as exc:
                logger.error("调度任务 [%s] 执行失败: %s", entry.job_id, exc)
                entry.last_run = datetime.now()
                entry.compute_next_run()


def _next_cron_time(expression: str) -> datetime:
    """
    简化版 cron 解析器，支持 "分 时 日 月 星期" 格式。
    仅处理简单场景，复杂 cron 建议使用 croniter 库。
    """
    parts = expression.strip().split()
    now = datetime.now()

    if len(parts) < 2:
        return now + timedelta(hours=1)

    minute = int(parts[0]) if parts[0] != "*" else now.minute
    hour = int(parts[1]) if parts[1] != "*" else now.hour

    candidate = now.replace(minute=minute, second=0, microsecond=0)
    if len(parts) >= 2 and parts[1] != "*":
        candidate = candidate.replace(hour=hour)

    if candidate <= now:
        if parts[1] != "*":
            candidate += timedelta(days=1)
        elif parts[0] != "*":
            candidate += timedelta(hours=1)
        else:
            candidate += timedelta(minutes=1)

    return candidate
