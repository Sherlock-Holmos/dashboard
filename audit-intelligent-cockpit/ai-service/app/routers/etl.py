"""
ETL 数据融合框架 API 路由。

提供管道管理、执行、监控、质量报告等 REST 接口。
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

logger = logging.getLogger("etl.router")

router = APIRouter(prefix="/api/etl", tags=["ETL 数据融合"])


# ============================================================
# Pydantic 模型
# ============================================================

class PipelineInfo(BaseModel):
    pipeline_id: str
    name: str
    description: str
    stage_count: int
    stages: list[str]


class PipelineRunRequest(BaseModel):
    pipeline_id: str
    params: dict[str, Any] = Field(default_factory=dict)


class PipelineRunResult(BaseModel):
    pipeline_id: str
    status: str
    started_at: str | None = None
    finished_at: str | None = None
    duration_seconds: float | None = None
    row_count: int | None = None
    stages_completed: int = 0
    errors: list[str] = Field(default_factory=list)
    quality_report: dict[str, Any] | None = None


class RunAllResult(BaseModel):
    total: int
    succeeded: int
    failed: int
    results: list[PipelineRunResult]


class ScheduleEntryInfo(BaseModel):
    pipeline_id: str
    schedule_type: str  # interval / cron / once
    schedule_config: str
    enabled: bool


class ScheduleRequest(BaseModel):
    pipeline_id: str
    schedule_type: str = "interval"
    interval_seconds: int = 3600
    cron_expr: str | None = None
    enabled: bool = True


class QualityReportRequest(BaseModel):
    pipeline_id: str
    format: str = "json"  # json / markdown / text


class EngineStatus(BaseModel):
    registered_pipelines: int
    run_history_count: int
    scheduler_running: bool
    pipelines: list[PipelineInfo]


# ============================================================
# 引擎单例
# ============================================================

_engine = None
_scheduler = None
_monitor = None


def get_engine():
    """获取全局 ETL 引擎实例。"""
    global _engine
    if _engine is None:
        from ..etl.engine import ETLEngine
        _engine = ETLEngine()
    return _engine


def get_scheduler():
    global _scheduler
    if _scheduler is None:
        from ..etl.scheduler.scheduler import ETLScheduler
        engine = get_engine()
        _scheduler = ETLScheduler(run_callback=lambda pid, params: engine.run(pid, params=params))
    return _scheduler


def get_monitor():
    global _monitor
    if _monitor is None:
        from ..etl.scheduler.monitor import ETLMonitor
        _monitor = ETLMonitor()
    return _monitor


def init_etl_engine(db_url: str = "") -> None:
    """应用启动时调用，注册预置管道。"""
    engine = get_engine()
    from ..etl.pipelines.setup import register_all_pipelines
    register_all_pipelines(engine, db_url=db_url)
    logger.info("ETL 引擎初始化完成，已注册 %d 条管道", len(engine.list_pipelines()))


# ============================================================
# 路由端点
# ============================================================

# ---- 引擎状态 ----

@router.get("/status", response_model=EngineStatus, summary="获取 ETL 引擎状态")
def get_status():
    engine = get_engine()
    pipeline_descs = engine.list_pipelines()
    pipelines = []
    for desc in pipeline_descs:
        pipelines.append(PipelineInfo(
            pipeline_id=desc["pipeline_id"],
            name=desc["name"],
            description=desc.get("description", ""),
            stage_count=len(desc.get("stages", [])),
            stages=[s["name"] for s in desc.get("stages", [])],
        ))
    scheduler = get_scheduler()
    return EngineStatus(
        registered_pipelines=len(pipeline_descs),
        run_history_count=len(engine.get_run_history()),
        scheduler_running=scheduler.is_running,
        pipelines=pipelines,
    )


# ---- 管道列表 ----

@router.get("/pipelines", response_model=list[PipelineInfo], summary="列出所有管道")
def list_pipelines():
    engine = get_engine()
    result = []
    for desc in engine.list_pipelines():
        result.append(PipelineInfo(
            pipeline_id=desc["pipeline_id"],
            name=desc["name"],
            description=desc.get("description", ""),
            stage_count=len(desc.get("stages", [])),
            stages=[s["name"] for s in desc.get("stages", [])],
        ))
    return result


# ---- 管道详情 ----

@router.get("/pipelines/{pipeline_id}", response_model=PipelineInfo, summary="获取管道详情")
def get_pipeline(pipeline_id: str):
    engine = get_engine()
    p = engine.get_pipeline(pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"管道 '{pipeline_id}' 不存在")
    return PipelineInfo(
        pipeline_id=p.pipeline_id,
        name=p.name,
        description=p.description or "",
        stage_count=len(p.stages),
        stages=[s.name for s in p.stages],
    )


# ---- 执行单管道 ----

@router.post("/run", response_model=PipelineRunResult, summary="执行指定管道")
def run_pipeline(req: PipelineRunRequest):
    engine = get_engine()
    monitor = get_monitor()

    p = engine.get_pipeline(req.pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"管道 '{req.pipeline_id}' 不存在")

    try:
        ctx = engine.run(req.pipeline_id, params=req.params)
    except Exception as e:
        logger.exception("管道 %s 执行失败", req.pipeline_id)
        raise HTTPException(status_code=500, detail=str(e))

    # 收集指标
    summary = ctx.summary()
    monitor.record_run({
        "pipeline_id": req.pipeline_id,
        "started_at": summary.get("started_at"),
        "finished_at": summary.get("finished_at"),
        "status": summary.get("status", "unknown"),
        "total_rows_out": ctx.row_count,
    })

    return PipelineRunResult(
        pipeline_id=req.pipeline_id,
        status=summary.get("status", "unknown"),
        started_at=summary.get("started_at"),
        finished_at=summary.get("finished_at"),
        duration_seconds=summary.get("duration_seconds"),
        row_count=ctx.row_count,
        stages_completed=len([s for s in summary.get("stages", []) if s.get("status") == "success"]),
        errors=[str(e) for e in ctx.errors],
        quality_report=ctx.metadata.get("quality_report"),
    )


# ---- 执行全部管道 ----

@router.post("/run-all", response_model=RunAllResult, summary="执行所有管道")
def run_all():
    engine = get_engine()
    ctx_list = engine.run_all()

    results = []
    succeeded = 0
    for ctx in ctx_list:
        summary = ctx.summary()
        status = summary.get("status", "unknown")
        pid = summary.get("pipeline_id", "unknown")
        if status == "success":
            succeeded += 1
        results.append(PipelineRunResult(
            pipeline_id=pid,
            status=status,
            started_at=summary.get("started_at"),
            finished_at=summary.get("finished_at"),
            duration_seconds=summary.get("duration_seconds"),
            row_count=ctx.row_count,
            stages_completed=len([s for s in summary.get("stages", []) if s.get("status") == "success"]),
            errors=[str(e) for e in ctx.errors],
        ))

    return RunAllResult(
        total=len(results),
        succeeded=succeeded,
        failed=len(results) - succeeded,
        results=results,
    )


# ---- 执行历史 ----

@router.get("/history", summary="获取管道执行历史")
def get_history(
    pipeline_id: Optional[str] = Query(None, description="按管道 ID 过滤"),
    limit: int = Query(20, ge=1, le=100),
):
    engine = get_engine()
    return engine.get_run_history(pipeline_id=pipeline_id, limit=limit)


# ---- 数据预览 ----

@router.post("/preview/{pipeline_id}", summary="执行管道并预览数据（前 N 行）")
def preview_pipeline(
    pipeline_id: str,
    rows: int = Query(20, ge=1, le=500),
):
    engine = get_engine()
    p = engine.get_pipeline(pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"管道 '{pipeline_id}' 不存在")

    try:
        ctx = engine.run(pipeline_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    df = ctx.df
    if df is None or df.empty:
        return {"columns": [], "data": [], "total_rows": 0}

    preview = df.head(rows)
    # 安全序列化
    records = []
    for _, row in preview.iterrows():
        record = {}
        for col in preview.columns:
            val = row[col]
            if hasattr(val, "isoformat"):
                record[col] = val.isoformat()
            elif isinstance(val, float) and (val != val):  # NaN
                record[col] = None
            else:
                record[col] = val
        records.append(record)

    return {
        "columns": list(preview.columns),
        "data": records,
        "total_rows": len(df),
    }


# ---- 数据质量 ----

@router.post("/quality/{pipeline_id}", summary="运行管道并返回质量报告")
def quality_report(pipeline_id: str):
    engine = get_engine()
    p = engine.get_pipeline(pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"管道 '{pipeline_id}' 不存在")

    try:
        ctx = engine.run(pipeline_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 强制执行质量检查
    from ..etl.quality.checker import DataQualityChecker
    from ..etl.quality.profiler import DataProfiler

    result = {}
    if ctx.df is not None and not ctx.df.empty:
        checker = DataQualityChecker()
        checker.check(ctx, {"dimensions": ["completeness", "uniqueness", "consistency", "timeliness"]})
        result["quality"] = ctx.metadata.get("quality_report", {})

        profiler = DataProfiler()
        profile_ctx = profiler.profile(ctx)
        result["profile"] = ctx.metadata.get("data_profile", {})
    else:
        result["quality"] = {"score": 0, "message": "无数据"}

    result["row_count"] = ctx.row_count
    result["pipeline_id"] = pipeline_id
    return result


# ---- 调度管理 ----

@router.post("/schedule", summary="为管道配置调度")
def schedule_pipeline(req: ScheduleRequest):
    engine = get_engine()
    p = engine.get_pipeline(req.pipeline_id)
    if not p:
        raise HTTPException(status_code=404, detail=f"管道 '{req.pipeline_id}' 不存在")

    from ..etl.scheduler.scheduler import ScheduleEntry

    scheduler = get_scheduler()
    entry = ScheduleEntry(
        job_id=f"schedule_{req.pipeline_id}",
        pipeline_id=req.pipeline_id,
        schedule_type=req.schedule_type,
        interval_seconds=req.interval_seconds,
        cron_expression=req.cron_expr,
        enabled=req.enabled,
    )
    scheduler.add_schedule(entry)

    return {"message": f"管道 '{req.pipeline_id}' 调度已配置", "schedule_type": req.schedule_type}


@router.delete("/schedule/{pipeline_id}", summary="移除管道调度")
def remove_schedule(pipeline_id: str):
    scheduler = get_scheduler()
    scheduler.remove_schedule(f"schedule_{pipeline_id}")
    return {"message": f"管道 '{pipeline_id}' 调度已移除"}


@router.get("/schedule", summary="列出所有调度配置")
def list_schedules():
    scheduler = get_scheduler()
    return scheduler.list_schedules()


@router.post("/schedule/start", summary="启动调度器")
def start_scheduler():
    scheduler = get_scheduler()
    if scheduler.is_running:
        return {"message": "调度器已在运行"}
    scheduler.start()
    return {"message": "调度器已启动"}


@router.post("/schedule/stop", summary="停止调度器")
def stop_scheduler():
    scheduler = get_scheduler()
    scheduler.stop()
    return {"message": "调度器已停止"}


# ---- 监控指标 ----

@router.get("/monitor/stats", summary="获取管道运行统计")
def get_monitor_stats(pipeline_id: Optional[str] = None):
    monitor = get_monitor()
    if pipeline_id:
        return monitor.get_pipeline_metrics(pipeline_id)
    return monitor.get_statistics()


@router.get("/monitor/alerts", summary="获取告警记录")
def get_alerts(limit: int = Query(50, ge=1, le=200)):
    monitor = get_monitor()
    alerts = monitor.get_alerts(limit=limit)
    return alerts


# ---- 组件注册表 ----

@router.get("/components", summary="列出所有可用的 ETL 组件")
def list_components():
    from ..etl.registry import ComponentRegistry
    registry = ComponentRegistry()
    return {
        "connectors": registry.list_components("connector"),
        "transformers": registry.list_components("transformer"),
        "loaders": registry.list_components("loader"),
        "quality_checkers": registry.list_components("quality_checker"),
    }
