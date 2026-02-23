from app.api.v1.common import build_list_router
from app.models.entities import FuelTransaction

router = build_list_router('fuel_events', FuelTransaction)
