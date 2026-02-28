"""ETL 监控器 — 运行时指标收集与告警。"""

from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable

logger = logging.getLogger("etl.monitor")


@dataclass
class AlertRule:
    """告警规则。"""

    name: str
    condition: str      # duration_exceeded | rows_below | error_rate_high | pipeline_failed
    threshold: float
    pipeline_id: str = ""  # 空则匹配所有
    enabled: bool = True
    callback: Callable[[dict[str, Any]], None] | None = None


class ETLMonitor:
    """
    ETL 运行监控器。

    功能：
    - 收集管道运行指标
    - 告警规则检查
    - 运行时统计查询

    用法::

        monitor = ETLMonitor()
        monitor.add_alert_rule(AlertRule(
            name="slow_pipeline",
            condition="duration_exceeded",
            threshold=300,
        ))
        monitor.record_run(context.summary())
    """

    def __init__(self, max_history: int = 1000) -> None:
        self._metrics: deque[dict[str, Any]] = deque(maxlen=max_history)
        self._alert_rules: list[AlertRule] = []
        self._alerts: deque[dict[str, Any]] = deque(maxlen=500)
        self._counters: dict[str, int] = {
            "total_runs": 0,
            "success_runs": 0,
            "failed_runs": 0,
            "total_rows": 0,
        }

    # ── 指标记录 ──

    def record_run(self, summary: dict[str, Any]) -> None:
        """记录管道运行指标并检查告警。"""
        self._metrics.append(summary)
        self._counters["total_runs"] += 1

        if summary.get("status") == "success":
            self._counters["success_runs"] += 1
            self._counters["total_rows"] += summary.get("total_rows_out", 0)
        elif summary.get("status") == "failed":
            self._counters["failed_runs"] += 1

        # 检查告警
        self._check_alerts(summary)

    # ── 告警 ──

    def add_alert_rule(self, rule: AlertRule) -> None:
        self._alert_rules.append(rule)
        logger.info("添加告警规则: %s (condition=%s, threshold=%.1f)", rule.name, rule.condition, rule.threshold)

    def remove_alert_rule(self, name: str) -> None:
        self._alert_rules = [r for r in self._alert_rules if r.name != name]

    def get_alerts(self, limit: int = 50) -> list[dict[str, Any]]:
        return list(self._alerts)[-limit:]

    def _check_alerts(self, summary: dict[str, Any]) -> None:
        pipeline_id = summary.get("pipeline_id", "")
        for rule in self._alert_rules:
            if not rule.enabled:
                continue
            if rule.pipeline_id and rule.pipeline_id != pipeline_id:
                continue

            triggered = False
            message = ""

            if rule.condition == "duration_exceeded":
                duration = summary.get("duration_sec", 0)
                if duration > rule.threshold:
                    triggered = True
                    message = f"管道 [{pipeline_id}] 执行耗时 {duration:.1f}s 超过阈值 {rule.threshold}s"

            elif rule.condition == "rows_below":
                rows = summary.get("total_rows_out", 0)
                if rows < rule.threshold:
                    triggered = True
                    message = f"管道 [{pipeline_id}] 输出行数 {rows} 低于阈值 {int(rule.threshold)}"

            elif rule.condition == "error_rate_high":
                total = self._counters["total_runs"]
                failed = self._counters["failed_runs"]
                if total > 0:
                    rate = failed / total * 100
                    if rate > rule.threshold:
                        triggered = True
                        message = f"ETL 失败率 {rate:.1f}% 超过阈值 {rule.threshold}%"

            elif rule.condition == "pipeline_failed":
                if summary.get("status") == "failed":
                    triggered = True
                    errors = summary.get("errors", [])
                    error_msg = errors[0].get("message", "") if errors else "未知错误"
                    message = f"管道 [{pipeline_id}] 执行失败: {error_msg}"

            if triggered:
                alert = {
                    "rule": rule.name,
                    "condition": rule.condition,
                    "message": message,
                    "pipeline_id": pipeline_id,
                    "timestamp": datetime.now().isoformat(),
                    "severity": "warning" if rule.condition != "pipeline_failed" else "error",
                }
                self._alerts.append(alert)
                logger.warning("告警触发: [%s] %s", rule.name, message)
                if rule.callback:
                    try:
                        rule.callback(alert)
                    except Exception as exc:
                        logger.error("告警回调失败: %s", exc)

    # ── 统计查询 ──

    def get_statistics(self) -> dict[str, Any]:
        """获取全局 ETL 运行统计。"""
        total = self._counters["total_runs"]
        success = self._counters["success_runs"]
        failed = self._counters["failed_runs"]

        recent = list(self._metrics)[-20:]
        durations = [m.get("duration_sec", 0) for m in recent if m.get("status") == "success"]
        avg_duration = round(sum(durations) / len(durations), 2) if durations else 0

        pipelines_stats: dict[str, dict] = {}
        for m in self._metrics:
            pid = m.get("pipeline_id", "unknown")
            if pid not in pipelines_stats:
                pipelines_stats[pid] = {"runs": 0, "success": 0, "failed": 0, "total_rows": 0}
            pipelines_stats[pid]["runs"] += 1
            if m.get("status") == "success":
                pipelines_stats[pid]["success"] += 1
                pipelines_stats[pid]["total_rows"] += m.get("total_rows_out", 0)
            elif m.get("status") == "failed":
                pipelines_stats[pid]["failed"] += 1

        return {
            "total_runs": total,
            "success_runs": success,
            "failed_runs": failed,
            "success_rate": round(success / total * 100, 2) if total else 0,
            "total_rows_processed": self._counters["total_rows"],
            "avg_duration_sec": avg_duration,
            "active_alerts": len([a for a in self._alerts if True]),  # 简化判断
            "pipeline_stats": pipelines_stats,
        }

    def get_pipeline_metrics(self, pipeline_id: str, limit: int = 20) -> list[dict[str, Any]]:
        """获取指定管道的历史指标。"""
        runs = [m for m in self._metrics if m.get("pipeline_id") == pipeline_id]
        return runs[-limit:]
