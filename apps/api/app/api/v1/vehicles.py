from app.api.v1.common import build_list_router
from app.models.entities import Vehicle

router = build_list_router('vehicles', Vehicle)
