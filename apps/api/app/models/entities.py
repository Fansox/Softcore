from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base


class Tenant(Base):
    __tablename__ = 'tenants'
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)


class City(Base):
    __tablename__ = 'cities'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, ForeignKey('tenants.id'), index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    __table_args__ = (UniqueConstraint('tenant_id', 'name', name='uq_city_tenant_name'),)


class Vehicle(Base):
    __tablename__ = 'vehicles'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    plate: Mapped[str] = mapped_column(String, nullable=False)
    city: Mapped[str] = mapped_column(String, nullable=False)
    __table_args__ = (UniqueConstraint('tenant_id', 'plate', name='uq_vehicle_tenant_plate'),)


class Driver(Base):
    __tablename__ = 'drivers'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    display_name: Mapped[str] = mapped_column(String, nullable=False)
    city: Mapped[str] = mapped_column(String, nullable=False)
    __table_args__ = (UniqueConstraint('tenant_id', 'display_name', 'city', name='uq_driver_tenant_name_city'),)


class ExternalIdentity(Base):
    __tablename__ = 'external_identities'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    source: Mapped[str] = mapped_column(String)
    entity_type: Mapped[str] = mapped_column(String)
    external_key: Mapped[str] = mapped_column(String)
    canonical_type: Mapped[str] = mapped_column(String)
    canonical_id: Mapped[str] = mapped_column(String)
    confidence_score: Mapped[float] = mapped_column(Float, default=1.0)
    notes: Mapped[str | None] = mapped_column(Text)
    __table_args__ = (UniqueConstraint('tenant_id', 'source', 'entity_type', 'external_key', name='uq_ext_ident'),)


class IdentityQuarantine(Base):
    __tablename__ = 'identity_quarantine'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    source: Mapped[str] = mapped_column(String)
    entity_type: Mapped[str] = mapped_column(String)
    unresolved_key: Mapped[str] = mapped_column(String)
    reason: Mapped[str] = mapped_column(String)
    suggested_candidates: Mapped[dict] = mapped_column(JSON, default={})
    confidence_score: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String, default='pending')


class IngestRun(Base):
    __tablename__ = 'ingest_runs'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    source: Mapped[str] = mapped_column(String, index=True)
    idempotency_key: Mapped[str] = mapped_column(String)
    input_hash: Mapped[str | None] = mapped_column(String)
    status: Mapped[str] = mapped_column(String, default='started')
    records_read: Mapped[int] = mapped_column(Integer, default=0)
    records_inserted: Mapped[int] = mapped_column(Integer, default=0)
    error_payload: Mapped[dict | None] = mapped_column(JSON)
    started_at_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at_utc: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
    __table_args__ = (UniqueConstraint('tenant_id', 'source', 'idempotency_key', name='uq_ingest_tenant_source_key'),)


class RawEvent(Base):
    __tablename__ = 'raw_events'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    source: Mapped[str] = mapped_column(String, index=True)
    event_type: Mapped[str] = mapped_column(String)
    dedup_key_hash: Mapped[str] = mapped_column(String)
    received_at_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    source_event_time_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True))
    external_identifiers: Mapped[dict | None] = mapped_column(JSON)
    payload_json: Mapped[dict] = mapped_column(JSON)
    ingest_run_id: Mapped[int] = mapped_column(ForeignKey('ingest_runs.id'))
    __table_args__ = (UniqueConstraint('tenant_id', 'source', 'dedup_key_hash', name='uq_raw_tenant_source_dedup'),)


class AssignmentTimeline(Base):
    __tablename__ = 'assignment_timeline'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    driver_id: Mapped[int] = mapped_column(ForeignKey('drivers.id'))
    vehicle_id: Mapped[int] = mapped_column(ForeignKey('vehicles.id'))
    start_time_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True))
    end_time_utc: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))


class RevenueEvent(Base):
    __tablename__ = 'revenue_events'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    driver_id: Mapped[int] = mapped_column(ForeignKey('drivers.id'))
    vehicle_id: Mapped[int] = mapped_column(ForeignKey('vehicles.id'))
    city: Mapped[str] = mapped_column(String)
    ride_time_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), index=True)
    gross_amount_eur: Mapped[float] = mapped_column(Numeric(10, 2))
    net_amount_eur: Mapped[float | None] = mapped_column(Numeric(10, 2))
    deductions_eur: Mapped[float | None] = mapped_column(Numeric(10, 2))


class FuelTransaction(Base):
    __tablename__ = 'fuel_transactions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    driver_id: Mapped[int | None] = mapped_column(ForeignKey('drivers.id'))
    station_branch: Mapped[str] = mapped_column(String)
    card_id: Mapped[str] = mapped_column(String)
    event_time_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), index=True)
    amount_eur: Mapped[float] = mapped_column(Numeric(10, 2))
    liters: Mapped[float | None] = mapped_column(Float)


class GpsOdometerReading(Base):
    __tablename__ = 'gps_odometer_readings'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    vehicle_id: Mapped[int | None] = mapped_column(ForeignKey('vehicles.id'))
    event_time_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), index=True)
    odometer_km: Mapped[float] = mapped_column(Float)


class Ticket(Base):
    __tablename__ = 'tickets'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    source: Mapped[str] = mapped_column(String, default='whatsapp')
    type: Mapped[str] = mapped_column(String)
    priority: Mapped[str] = mapped_column(String)
    message: Mapped[str] = mapped_column(Text)
    created_at_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Alert(Base):
    __tablename__ = 'alerts'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    severity: Mapped[str] = mapped_column(String)
    message: Mapped[str] = mapped_column(Text)
    created_at_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AnomalyFlag(Base):
    __tablename__ = 'anomaly_flags'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    rule_name: Mapped[str] = mapped_column(String)
    entity_type: Mapped[str] = mapped_column(String)
    entity_id: Mapped[str] = mapped_column(String)
    explanation: Mapped[str] = mapped_column(Text)
    evidence: Mapped[dict] = mapped_column(JSON)
    created_at_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = 'audit_logs'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    actor: Mapped[str] = mapped_column(String)
    action: Mapped[str] = mapped_column(String)
    entity_type: Mapped[str] = mapped_column(String)
    entity_id: Mapped[str] = mapped_column(String)
    before: Mapped[dict | None] = mapped_column(JSON)
    after: Mapped[dict | None] = mapped_column(JSON)
    created_at_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class VrpExport(Base):
    __tablename__ = 'vrp_exports'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    city: Mapped[str] = mapped_column(String)
    period_start_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True))
    period_end_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True))
    input_hash: Mapped[str] = mapped_column(String)
    output_hash: Mapped[str] = mapped_column(String)
    generator_version: Mapped[str] = mapped_column(String)
    format: Mapped[str] = mapped_column(String)
    artifact_path: Mapped[str] = mapped_column(String)


class VerificationSample(Base):
    __tablename__ = 'verification_samples'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    sample_date_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    city: Mapped[str] = mapped_column(String)
    driver_id: Mapped[int] = mapped_column(ForeignKey('drivers.id'))
    reason: Mapped[str] = mapped_column(String, default='daily_sampling')


class TvSummarySnapshot(Base):
    __tablename__ = 'tv_summary_snapshots'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    generated_at_utc: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    payload: Mapped[dict] = mapped_column(JSON)

