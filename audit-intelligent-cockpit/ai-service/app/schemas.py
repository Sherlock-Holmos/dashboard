from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


class RectificationItem(BaseModel):
    id: str
    dept: str
    issue: str
    status: str
    overdueDays: int
    owner: str
    dueDate: str


class DashboardKpi(BaseModel):
    total: int
    rectified: int
    overdue: int
    onTimeRate: float


class DepartmentItem(BaseModel):
    name: str
    rate: float
    overdue: int
    total: int


class TrendData(BaseModel):
    months: List[str]
    actual: List[float]
    forecast: List[float]


class DashboardOverview(BaseModel):
    now: str
    lastSync: str
    kpi: DashboardKpi
    departments: List[DepartmentItem]
    trend: TrendData
    issueTypes: List[str]
    predictionError: float
    reportText: str
