"""预置业务管道模块 — 提供审计业务场景的现成管道配置。"""

from .audit_data_pipeline import build_audit_data_pipeline  # noqa: F401
from .rectification_pipeline import build_rectification_pipeline  # noqa: F401
from .risk_indicator_pipeline import build_risk_indicator_pipeline  # noqa: F401
from .department_profile_pipeline import build_department_profile_pipeline  # noqa: F401
from .setup import register_all_pipelines  # noqa: F401
