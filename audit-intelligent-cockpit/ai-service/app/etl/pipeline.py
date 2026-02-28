"""管道定义与执行 — 声明式管道编排，支持阶段链、条件执行与重试。"""

from __future__ import annotations

import logging
import traceback
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional

import pandas as pd

from .context import PipelineContext, StageStatus
from .exceptions import PipelineError, RetryableError

logger = logging.getLogger("etl.pipeline")


class StageType(str, Enum):
    EXTRACT = "extract"
    TRANSFORM = "transform"
    LOAD = "load"
    QUALITY = "quality"
    CUSTOM = "custom"


@dataclass
class PipelineStage:
    """
    管道阶段配置。

    Attributes:
        name: 阶段名称
        stage_type: 阶段类型
        handler: 执行函数，签名 (ctx: PipelineContext, config: dict) -> PipelineContext
        config: 阶段配置参数
        enabled: 是否启用
        retry_count: 失败重试次数
        retry_delay_sec: 重试间隔（秒）
        condition: 可选的条件函数，返回 False 则跳过
        on_error: 错误处理策略 ("raise" | "skip" | "log")
    """

    name: str
    stage_type: StageType
    handler: Callable[[PipelineContext, dict[str, Any]], PipelineContext]
    config: dict[str, Any] = field(default_factory=dict)
    enabled: bool = True
    retry_count: int = 0
    retry_delay_sec: float = 1.0
    condition: Optional[Callable[[PipelineContext], bool]] = None
    on_error: str = "raise"  # raise | skip | log


class Pipeline:
    """
    ETL 管道 — 按顺序执行一组 PipelineStage。

    用法::

        pipeline = Pipeline("audit_sync", "审计数据同步管道")
        pipeline.add_stage(PipelineStage(
            name="extract_db",
            stage_type=StageType.EXTRACT,
            handler=db_connector.extract,
            config={"query": "SELECT * FROM audit_data"}
        ))
        pipeline.add_stage(PipelineStage(
            name="clean",
            stage_type=StageType.TRANSFORM,
            handler=cleaner.transform,
            config={"drop_nulls": ["owner"]}
        ))
        pipeline.add_stage(PipelineStage(
            name="load_target",
            stage_type=StageType.LOAD,
            handler=loader.load,
            config={"table": "dim_audit", "mode": "upsert"}
        ))
        ctx = pipeline.execute()
    """

    def __init__(self, pipeline_id: str, name: str = "", description: str = "", params: dict[str, Any] | None = None):
        self.pipeline_id = pipeline_id
        self.name = name or pipeline_id
        self.description = description
        self.stages: list[PipelineStage] = []
        self._params = params or {}
        self._hooks: dict[str, list[Callable]] = {
            "before_pipeline": [],
            "after_pipeline": [],
            "before_stage": [],
            "after_stage": [],
            "on_error": [],
        }

    def add_stage(self, stage: PipelineStage) -> "Pipeline":
        self.stages.append(stage)
        return self

    def add_hook(self, event: str, fn: Callable) -> "Pipeline":
        if event in self._hooks:
            self._hooks[event].append(fn)
        return self

    def execute(self, params: dict[str, Any] | None = None) -> PipelineContext:
        """执行管道中所有阶段。"""
        merged_params = {**self._params, **(params or {})}
        ctx = PipelineContext(
            pipeline_id=self.pipeline_id,
            pipeline_name=self.name,
            params=merged_params,
        )
        ctx.mark_pipeline_start()

        # before_pipeline hooks
        for hook in self._hooks["before_pipeline"]:
            hook(ctx)

        try:
            for stage in self.stages:
                ctx = self._execute_stage(stage, ctx)
                # 如果某阶段严重失败且策略为 raise，上面已抛异常
            ctx.mark_pipeline_success()
        except Exception as exc:
            ctx.mark_pipeline_failed(str(exc))
            for hook in self._hooks["on_error"]:
                hook(ctx, exc)
            raise

        # after_pipeline hooks
        for hook in self._hooks["after_pipeline"]:
            hook(ctx)

        return ctx

    def _execute_stage(self, stage: PipelineStage, ctx: PipelineContext) -> PipelineContext:
        """执行单个管道阶段，含重试与条件检查。"""
        if not stage.enabled:
            logger.info("阶段 [%s] 已禁用，跳过", stage.name)
            metrics = ctx.create_stage_metrics(stage.name)
            metrics.status = StageStatus.SKIPPED
            return ctx

        # 条件检查
        if stage.condition is not None:
            try:
                should_run = stage.condition(ctx)
            except Exception:
                should_run = True
            if not should_run:
                logger.info("阶段 [%s] 条件不满足，跳过", stage.name)
                metrics = ctx.create_stage_metrics(stage.name)
                metrics.status = StageStatus.SKIPPED
                return ctx

        metrics = ctx.create_stage_metrics(stage.name)
        metrics.rows_in = ctx.row_count

        # before_stage hooks
        for hook in self._hooks["before_stage"]:
            hook(ctx, stage)

        last_error: Exception | None = None
        attempts = max(1, stage.retry_count + 1)

        for attempt in range(1, attempts + 1):
            try:
                metrics.mark_start()
                logger.info(
                    "执行阶段 [%s] (类型=%s, 尝试=%d/%d, 输入行数=%d)",
                    stage.name, stage.stage_type.value, attempt, attempts, metrics.rows_in,
                )
                ctx = stage.handler(ctx, stage.config)
                metrics.mark_success(rows_out=ctx.row_count)
                metrics.rows_dropped = max(0, metrics.rows_in - metrics.rows_out)
                logger.info(
                    "阶段 [%s] 完成: 输出行数=%d, 耗时=%.1fms",
                    stage.name, metrics.rows_out, metrics.duration_ms,
                )
                # after_stage hooks
                for hook in self._hooks["after_stage"]:
                    hook(ctx, stage, metrics)
                return ctx

            except RetryableError as exc:
                last_error = exc
                logger.warning("阶段 [%s] 可重试错误 (尝试 %d/%d): %s", stage.name, attempt, attempts, exc)
                if attempt < attempts:
                    import time
                    time.sleep(stage.retry_delay_sec)
                continue

            except Exception as exc:
                last_error = exc
                if stage.on_error == "skip":
                    logger.warning("阶段 [%s] 出错但策略为 skip，继续: %s", stage.name, exc)
                    metrics.mark_failed(str(exc))
                    ctx.add_error(stage.name, str(exc))
                    return ctx
                elif stage.on_error == "log":
                    logger.error("阶段 [%s] 出错 (log 模式): %s\n%s", stage.name, exc, traceback.format_exc())
                    metrics.mark_failed(str(exc))
                    ctx.add_error(stage.name, str(exc))
                    return ctx
                else:
                    metrics.mark_failed(str(exc))
                    ctx.add_error(stage.name, str(exc))
                    raise PipelineError(
                        f"阶段 [{stage.name}] 执行失败: {exc}",
                        pipeline_id=ctx.pipeline_id,
                        stage=stage.name,
                    ) from exc

        # 所有重试耗尽
        if last_error:
            metrics.mark_failed(str(last_error))
            ctx.add_error(stage.name, f"重试 {attempts} 次后仍失败: {last_error}")
            raise PipelineError(
                f"阶段 [{stage.name}] 重试 {attempts} 次后仍失败: {last_error}",
                pipeline_id=ctx.pipeline_id,
                stage=stage.name,
            ) from last_error

        return ctx

    def describe(self) -> dict[str, Any]:
        """返回管道描述信息。"""
        return {
            "pipeline_id": self.pipeline_id,
            "name": self.name,
            "description": self.description,
            "stages": [
                {
                    "name": s.name,
                    "type": s.stage_type.value,
                    "enabled": s.enabled,
                    "retry_count": s.retry_count,
                    "on_error": s.on_error,
                }
                for s in self.stages
            ],
            "params": self._params,
        }
