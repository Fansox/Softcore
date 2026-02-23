from app.api.v1.common import build_list_router
from app.models.entities import AssignmentTimeline

router = build_list_router('assignments', AssignmentTimeline)
