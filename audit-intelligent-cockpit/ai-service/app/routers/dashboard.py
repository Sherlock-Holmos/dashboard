from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..crud import generate_detail_items, generate_report, get_overview, refresh_state
from ..db import get_db
from ..schemas import DashboardOverview


router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/overview", response_model=DashboardOverview)
def dashboard_overview(db: Session = Depends(get_db)) -> dict:
    return get_overview(db)


@router.get("/refresh", response_model=DashboardOverview)
def dashboard_refresh(db: Session = Depends(get_db)) -> dict:
    return refresh_state(db)


@router.get("/report")
def dashboard_report(db: Session = Depends(get_db)) -> dict:
    return generate_report(db)


@router.get("/detail")
def dashboard_detail(topic: str = Query(..., min_length=1), db: Session = Depends(get_db)) -> dict:
    return generate_detail_items(db, topic)
