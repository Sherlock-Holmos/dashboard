from datetime import date, timedelta
import random

from sqlalchemy import select
from sqlalchemy.orm import Session

from .auth import hash_password
from .models import Department, Rectification, User


ISSUE_TYPES = ["资金管理", "制度执行", "资产管理", "采购管理", "工程管理", "信息安全"]
OWNERS = ["王敏", "李浩", "张雨", "陈晨", "周妍"]


def seed_data(db: Session) -> None:
    has_departments = db.scalar(select(Department.id))
    if has_departments:
        return

    departments = [
        Department(name="财务部"),
        Department(name="审计部"),
        Department(name="工程部"),
        Department(name="信息部"),
        Department(name="采购部"),
        Department(name="行政部"),
    ]
    db.add_all(departments)

    admin = User(username="admin", hashed_password=hash_password("admin123"), role="admin")
    db.add(admin)
    db.flush()

    today = date.today()
    rectifications = []
    for index in range(120):
        dept = random.choice(departments)
        issue = random.choice(ISSUE_TYPES)
        owner = random.choice(OWNERS)
        created = today - timedelta(days=random.randint(30, 180))
        due = created + timedelta(days=random.randint(15, 45))
        if random.random() < 0.7:
            status = "已完成"
            completed = due - timedelta(days=random.randint(0, 5))
        else:
            status = "整改中"
            completed = None

        rectifications.append(
            Rectification(
                department_id=dept.id,
                issue_type=issue,
                status=status,
                due_date=due,
                completed_date=completed,
                owner=owner,
                created_at=created,
            )
        )

    db.add_all(rectifications)
    db.commit()
