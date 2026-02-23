from app.api.v1.common import build_list_router
from app.models.entities import AuditLog

router = build_list_router('audit_log', AuditLog)
