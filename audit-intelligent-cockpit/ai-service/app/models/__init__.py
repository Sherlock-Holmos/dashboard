"""ORM 模型定义 — 与 app/models.py 保持一致。

Python 优先解析 models/ 包而非 models.py，因此在此处定义全部 ORM 模型。
"""

from datetime import datetime, date

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    rectifications = relationship("Rectification", back_populates="department")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    role = Column(String(20), default="admin")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Rectification(Base):
    __tablename__ = "rectifications"

    id = Column(Integer, primary_key=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    issue_type = Column(String(50), nullable=False)
    status = Column(String(20), default="整改中")
    due_date = Column(Date, nullable=False)
    completed_date = Column(Date, nullable=True)
    owner = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    department = relationship("Department", back_populates="rectifications")
