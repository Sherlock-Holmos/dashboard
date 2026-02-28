#!/usr/bin/env python3
"""
ETL 数据管道命令行入口。

用法:
    python -m scripts.data_pipeline                # 运行所有管道
    python -m scripts.data_pipeline --pipeline rectification_sync
    python -m scripts.data_pipeline --list         # 列出管道
    python -m scripts.data_pipeline --status       # 查看状态
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

# 确保能导入 app 包
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("data_pipeline")


def main():
    parser = argparse.ArgumentParser(description="ETL 数据管道命令行工具")
    parser.add_argument("--pipeline", "-p", help="指定运行的管道 ID")
    parser.add_argument("--list", "-l", action="store_true", help="列出所有管道")
    parser.add_argument("--status", "-s", action="store_true", help="查看引擎状态")
    parser.add_argument("--quality", "-q", help="运行指定管道的质量检查")
    parser.add_argument("--db-url", default="", help="数据库连接 URL")
    parser.add_argument("--output", "-o", help="结果输出文件路径 (JSON)")
    args = parser.parse_args()

    # 初始化引擎
    from app.etl.engine import ETLEngine
    from app.etl.pipelines.setup import register_all_pipelines

    engine = ETLEngine()
    register_all_pipelines(engine, db_url=args.db_url)

    if args.list:
        _list_pipelines(engine)
        return

    if args.status:
        _show_status(engine)
        return

    if args.quality:
        _run_quality(engine, args.quality, args.output)
        return

    if args.pipeline:
        _run_single(engine, args.pipeline, args.output)
    else:
        _run_all(engine, args.output)


def _list_pipelines(engine):
    print("\n=== 已注册管道 ===")
    for pid in engine.list_pipelines():
        p = engine.get_pipeline(pid)
        if p:
            print(f"  [{pid}] {p.name}")
            print(f"    描述: {p.description}")
            print(f"    阶段: {', '.join(s.name for s in p.stages)}")
            print()


def _show_status(engine):
    print("\n=== ETL 引擎状态 ===")
    print(f"  已注册管道: {len(engine.list_pipelines())}")
    print(f"  运行历史: {len(engine.run_history)} 条")  
    print()


def _run_single(engine, pipeline_id: str, output: str | None):
    logger.info("运行管道: %s", pipeline_id)
    try:
        ctx = engine.run(pipeline_id)
        summary = ctx.summary()
        print(f"\n管道 [{pipeline_id}] 执行完成")
        print(f"  状态: {summary.get('status')}")
        print(f"  行数: {ctx.row_count}")
        print(f"  耗时: {summary.get('duration_seconds', 0):.2f}s")

        if ctx.errors:
            print(f"  错误: {len(ctx.errors)}")
            for err in ctx.errors[:5]:
                print(f"    - {err}")

        if output:
            _save_output(ctx, output)

    except Exception as e:
        logger.error("管道执行失败: %s", e)
        sys.exit(1)


def _run_all(engine, output: str | None):
    logger.info("运行所有管道...")
    results = engine.run_all()
    print(f"\n=== 执行完成: {len(results)} 条管道 ===")

    for pid, ctx in results.items():
        summary = ctx.summary()
        status = summary.get("status", "unknown")
        icon = "✓" if status == "success" else "✗"
        print(f"  {icon} [{pid}] {status} | {ctx.row_count} 行 | {summary.get('duration_seconds', 0):.2f}s")

    if output:
        combined = {}
        for pid, ctx in results.items():
            combined[pid] = ctx.summary()
        with open(output, "w", encoding="utf-8") as f:
            json.dump(combined, f, ensure_ascii=False, indent=2, default=str)
        print(f"\n结果已保存至: {output}")


def _run_quality(engine, pipeline_id: str, output: str | None):
    logger.info("运行质量检查: %s", pipeline_id)
    ctx = engine.run(pipeline_id)

    from app.etl.quality.checker import DataQualityChecker
    from app.etl.quality.reporter import QualityReporter

    checker = DataQualityChecker()
    checker.check(ctx, {"dimensions": ["completeness", "uniqueness", "consistency", "timeliness"]})

    reporter = QualityReporter()
    report = reporter.generate(ctx, fmt="text")
    print(report)

    if output:
        reporter_json = QualityReporter()
        json_report = reporter_json.generate(ctx, fmt="json")
        with open(output, "w", encoding="utf-8") as f:
            f.write(json_report)
        print(f"\n报告已保存至: {output}")


def _save_output(ctx, filepath: str):
    """保存管道输出数据。"""
    if ctx.df is not None and not ctx.df.empty:
        if filepath.endswith(".csv"):
            ctx.df.to_csv(filepath, index=False, encoding="utf-8-sig")
        else:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(
                    ctx.df.to_dict(orient="records"),
                    f,
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                )
        print(f"\n数据已保存至: {filepath}")


if __name__ == '__main__':
    main()
