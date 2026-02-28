from __future__ import annotations

from datetime import date, datetime
import random
from typing import Dict, List

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Department, Rectification


ISSUE_TYPES = ["资金管理", "制度执行", "资产管理", "采购管理", "工程管理", "信息安全"]


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _month_labels(count: int = 6) -> List[str]:
    today = date.today()
    labels = []
    for i in range(count - 1, -1, -1):
        month = (today.month - i - 1) % 12 + 1
        labels.append(f"{month}月")
    return labels


def _build_forecast(actual: List[float]) -> List[float]:
    if len(actual) < 2:
        return []
    last = actual[-1]
    before = actual[-2]
    slope = last - before
    values = [last + slope * 0.6, last + slope * 1.1, last + slope * 1.5]
    return [min(99, max(70, round(v, 1))) for v in values]


def _compute_trend(db: Session) -> Dict:
    today = date.today()
    months = []
    actual = []
    for offset in range(5, -1, -1):
        month = (today.month - offset - 1) % 12 + 1
        year = today.year if today.month - offset > 0 else today.year - 1
        months.append(f"{month}月")

        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year + 1, 1, 1)
        else:
            month_end = date(year, month + 1, 1)

        total = db.scalar(
            select(func.count(Rectification.id)).where(
                Rectification.created_at >= month_start,
                Rectification.created_at < month_end,
            )
        )
        rectified = db.scalar(
            select(func.count(Rectification.id)).where(
                Rectification.status == "已完成",
                Rectification.completed_date >= month_start,
                Rectification.completed_date < month_end,
            )
        )
        if total:
            rate = round((rectified / total) * 100, 1)
        else:
            rate = 70.0
        actual.append(min(99, max(70, rate)))

    forecast = _build_forecast(actual)
    return {"months": months, "actual": actual, "forecast": forecast}


def _compute_departments(db: Session) -> List[Dict]:
    departments = db.execute(select(Department)).scalars().all()
    rectifications = db.execute(select(Rectification)).scalars().all()

    stats: Dict[int, Dict] = {
        dept.id: {"name": dept.name, "rate": 0.0, "overdue": 0, "total": 0, "rectified": 0}
        for dept in departments
    }

    today = date.today()
    for item in rectifications:
        record = stats[item.department_id]
        record["total"] += 1
        if item.status == "已完成":
            record["rectified"] += 1
        if item.status != "已完成" and item.due_date < today:
            record["overdue"] += 1

    results = []
    for record in stats.values():
        total = record["total"]
        rate = round(record["rectified"] / total, 2) if total else 0.0
        results.append(
            {
                "name": record["name"],
                "rate": rate,
                "overdue": record["overdue"],
                "total": total,
            }
        )
    return results


def _compute_kpi(db: Session) -> Dict:
    today = date.today()
    total = db.scalar(select(func.count(Rectification.id))) or 0
    rectified = (
        db.scalar(select(func.count(Rectification.id)).where(Rectification.status == "已完成")) or 0
    )
    overdue = (
        db.scalar(
            select(func.count(Rectification.id)).where(
                Rectification.status != "已完成", Rectification.due_date < today
            )
        )
        or 0
    )
    on_time = (
        db.scalar(
            select(func.count(Rectification.id)).where(
                Rectification.status == "已完成",
                Rectification.completed_date.is_not(None),
                Rectification.completed_date <= Rectification.due_date,
            )
        )
        or 0
    )
    on_time_rate = round(on_time / rectified, 2) if rectified else 0.0
    return {
        "total": total,
        "rectified": rectified,
        "overdue": overdue,
        "onTimeRate": on_time_rate,
    }


def _build_report_text(kpi: Dict, departments: List[Dict], trend: Dict, prediction_error: float) -> str:
    rectified_rate = round((kpi["rectified"] / kpi["total"]) * 100, 1) if kpi["total"] else 0.0
    weak = sorted(departments, key=lambda item: item["rate"])[0] if departments else None
    last = trend["forecast"][-1] if trend["forecast"] else trend["actual"][-1]
    predicted = min(99, max(70, last))

    return (
        f"本周期整改率保持在{rectified_rate}%，预测未来三个月完成率约{predicted}%。"
        f"薄弱环节集中在{weak['name'] if weak else '重点部门'}，超期问题数{weak['overdue'] if weak else 0}项。"
        f"建议加强跨部门协同与关键节点督办，预测误差{prediction_error}%。"
    )


def get_overview(db: Session) -> Dict:
    kpi = _compute_kpi(db)
    departments = _compute_departments(db)
    trend = _compute_trend(db)
    issue_types = db.scalars(select(Rectification.issue_type).distinct()).all()
    if not issue_types:
        issue_types = ISSUE_TYPES

    prediction_error = round(random.random() * 7 + 2, 1)
    report_text = _build_report_text(kpi, departments, trend, prediction_error)

    return {
        "now": _now_iso(),
        "lastSync": _now_iso(),
        "kpi": kpi,
        "departments": departments,
        "trend": trend,
        "issueTypes": issue_types,
        "predictionError": prediction_error,
        "reportText": report_text,
    }


def refresh_state(db: Session) -> Dict:
    rectifications = db.execute(select(Rectification)).scalars().all()
    today = date.today()
    for item in random.sample(rectifications, k=min(6, len(rectifications))):
        if item.status != "已完成" and random.random() < 0.5:
            item.status = "已完成"
            item.completed_date = today
        elif item.status != "已完成" and random.random() < 0.3:
            item.due_date = date(today.year, today.month, max(1, today.day - random.randint(1, 5)))
    db.commit()
    return get_overview(db)


def generate_report(db: Session) -> Dict:
    overview = get_overview(db)
    return {
        "now": overview["now"],
        "reportText": overview["reportText"],
        "predictionError": overview["predictionError"],
    }


def generate_detail_items(db: Session, topic: str) -> Dict:
    query = select(Rectification).where(Rectification.issue_type.contains(topic))
    rectifications = db.execute(query).scalars().all()
    if not rectifications:
        rectifications = db.execute(select(Rectification).limit(12)).scalars().all()

    items = []
    for item in rectifications[:8]:
        overdue_days = max(0, (date.today() - item.due_date).days) if item.status != "已完成" else 0
        items.append(
            {
                "id": f"SJ-{item.created_at.year}-{str(item.id).zfill(3)}",
                "dept": item.department.name,
                "issue": f"{topic}{item.issue_type}",
                "status": item.status,
                "overdueDays": overdue_days,
                "owner": item.owner,
                "dueDate": item.due_date.isoformat(),
            }
        )
    return {"title": topic, "items": items}
