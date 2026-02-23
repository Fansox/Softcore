from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class BoltEvent(BaseModel):
    tenant_id: str
    source_event_id: str | None = None
    event_time_utc: datetime
    driver_display_name: str
    vehicle_plate: str
    city: str
    ride_revenue_gross_eur: float
    currency: str = 'EUR'
    raw_external_ids: dict = {}


class BoltSession(BaseModel):
    tenant_id: str
    session_id: str | None = None
    event_type: Literal['online', 'offline']
    event_time_utc: datetime
    driver_display_name: str
    vehicle_plate: str
    city: str
    raw_external_ids: dict = {}


class RuptelaOdometer(BaseModel):
    tenant_id: str
    event_time_utc: datetime
    vehicle_plate: str | None = None
    vehicle_external_key: str | None = None
    odometer_km: float


class CcsFuelTx(BaseModel):
    tenant_id: str
    tx_id: str | None = None
    event_time_utc: datetime
    card_id: str
    driver_display_name: str | None = None
    driver_external_key: str | None = None
    station_branch: str
    amount_eur: float
    liters: float | None = None


class WhatsappMsg(BaseModel):
    tenant_id: str
    message_id: str | None = None
    event_time_utc: datetime
    sender: str
    text: str
    inferred_type: str | None = None
    inferred_priority: str | None = None


class VrpEntry(BaseModel):
    driver_id: int
    driver_display_name: str
    vehicle_id: int | None = None
    trip_count: int
    revenue_gross_eur: float
    notes: str | None = None


class VrpBatch(BaseModel):
    tenant_id: str
    city: str
    period_start_utc: datetime
    period_end_utc: datetime
    entries: list[VrpEntry]
    input_hash: str
    generator_version: str
