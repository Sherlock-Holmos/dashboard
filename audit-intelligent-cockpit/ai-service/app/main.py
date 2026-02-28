import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import SessionLocal, engine
from .models import Base
from .routers import auth as auth_router
from .routers import dashboard as dashboard_router
from .routers import etl as etl_router
from .seed import seed_data

# ---------------------------------------------------------------------------
# 日志配置
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("app")

# ---------------------------------------------------------------------------
# FastAPI 应用
# ---------------------------------------------------------------------------
app = FastAPI(
    title="审计智能驾驶舱 API",
    version="2.0.0",
    description="审计整改数据驾驶舱后端服务，含 ETL 数据融合引擎",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(dashboard_router.router)
app.include_router(etl_router.router)


@app.on_event("startup")
def on_startup() -> None:
    # 1. 数据库建表
    Base.metadata.create_all(bind=engine)

    # 2. 种子数据
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()

    # 3. 初始化 ETL 引擎并注册预置管道
    try:
        etl_router.init_etl_engine(db_url=settings.database_url)
        logger.info("ETL 数据融合引擎初始化完成")
    except Exception:
        logger.exception("ETL 引擎初始化失败，ETL 功能不可用")


@app.get("/api/health")
def health_check() -> dict:
    try:
        etl_engine = etl_router.get_engine()
        etl_status = {
            "ok": True,
            "pipelines": len(etl_engine.list_pipelines()),
        }
    except Exception:
        etl_status = {"ok": False}

    return {
        "status": "ok",
        "version": "2.0.0",
        "etl": etl_status,
    }
