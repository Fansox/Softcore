from app.api.v1.common import build_list_router
from app.models.entities import GpsOdometerReading

router = build_list_router('gps_odometer', GpsOdometerReading)
