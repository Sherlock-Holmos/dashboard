"""ETL 引擎 — 管道注册、执行、调度入口。"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Optional
from collections import OrderedDict

from .context import PipelineContext, StageStatus
from .exceptions import ETLError, PipelineError
from .pipeline import Pipeline
from .registry import ComponentRegistry

logger = logging.getLogger("etl.engine")

# 保留最近 N 次运行记录
_MAX_HISTORY = 200


class ETLEngine:
    """
    企业级 ETL 引擎。

    职责：
    - 注册和管理管道实例
    - 触发管道执行
    - 保存运行历史与指标
    - 提供查询接口

    用法::

        engine = ETLEngine()
        engine.register_pipeline(my_pipeline)
        result = engine.run("my_pipeline_id")
        print(result.summary())
    """

    def __init__(self) -> None:
        self._pipelines: dict[str, Pipeline] = {}
        self._run_history: OrderedDict[str, dict[str, Any]] = OrderedDict()
        self._registry = ComponentRegistry()
        self._registry.auto_register()
        self._running: set[str] = set()  # 正在运行的管道 ID
        logger.info("ETL 引擎初始化完成")

    @property
    def registry(self) -> ComponentRegistry:
        return self._registry

    # ── 管道管理 ──

    def register_pipeline(self, pipeline: Pipeline) -> None:
        self._pipelines[pipeline.pipeline_id] = pipeline
        logger.info("注册管道: %s (%s)", pipeline.pipeline_id, pipeline.name)

    def unregister_pipeline(self, pipeline_id: str) -> None:
        self._pipelines.pop(pipeline_id, None)

    def get_pipeline(self, pipeline_id: str) -> Pipeline | None:
        return self._pipelines.get(pipeline_id)

    def list_pipelines(self) -> list[dict[str, Any]]:
        return [p.describe() for p in self._pipelines.values()]

    # ── 执行 ──

    def run(self, pipeline_id: str, params: dict[str, Any] | None = None) -> PipelineContext:
        """同步执行指定管道。"""
        pipeline = self._pipelines.get(pipeline_id)
        if not pipeline:
            raise PipelineError(f"管道 [{pipeline_id}] 未注册", pipeline_id=pipeline_id)

        if pipeline_id in self._running:
            raise PipelineError(f"管道 [{pipeline_id}] 正在运行中，请勿重复触发", pipeline_id=pipeline_id)

        self._running.add(pipeline_id)
        try:
            ctx = pipeline.execute(params)
        except Exception:
            raise
        finally:
            self._running.discard(pipeline_id)

        # 保存运行记录
        record = ctx.summary()
        self._run_history[ctx.run_id] = record
        # 清理旧记录
        while len(self._run_history) > _MAX_HISTORY:
            self._run_history.popitem(last=False)

        return ctx

    def run_all(self, params: dict[str, Any] | None = None) -> list[PipelineContext]:
        """依次执行所有已注册管道。"""
        results: list[PipelineContext] = []
        for pid in list(self._pipelines.keys()):
            try:
                ctx = self.run(pid, params)
                results.append(ctx)
            except Exception as exc:
                logger.error("管道 [%s] 执行失败: %s", pid, exc)
                # 继续执行后续管道
        return results

    # ── 状态查询 ──

    def get_status(self) -> dict[str, Any]:
        """全局 ETL 状态。"""
        recent_runs = list(self._run_history.values())[-10:]
        total_runs = len(self._run_history)
        success_runs = sum(1 for r in self._run_history.values() if r["status"] == "success")
        failed_runs = sum(1 for r in self._run_history.values() if r["status"] == "failed")

        last_run_time = None
        if recent_runs:
            last_run_time = recent_runs[-1].get("finished_at") or recent_runs[-1].get("started_at")

        return {
            "engine_status": "running" if self._running else "idle",
            "registered_pipelines": len(self._pipelines),
            "running_pipelines": list(self._running),
            "total_runs": total_runs,
            "success_runs": success_runs,
            "failed_runs": failed_runs,
            "success_rate": round(success_runs / total_runs, 4) if total_runs else 0.0,
            "last_run_time": last_run_time,
            "recent_runs": recent_runs,
        }

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        return self._run_history.get(run_id)

    def get_run_history(self, pipeline_id: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
        runs = list(self._run_history.values())
        if pipeline_id:
            runs = [r for r in runs if r.get("pipeline_id") == pipeline_id]
        return runs[-limit:]

    # ── 组件快捷创建 ──

    def create_connector(self, connector_type: str, config: dict[str, Any] | None = None) -> Any:
        return self._registry.create("connector", connector_type, config)

    def create_transformer(self, transformer_type: str, config: dict[str, Any] | None = None) -> Any:
        return self._registry.create("transformer", transformer_type, config)

    def create_loader(self, loader_type: str, config: dict[str, Any] | None = None) -> Any:
        return self._registry.create("loader", loader_type, config)
