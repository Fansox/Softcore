import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.connectors.vrp_posters import ExportPoster
from app.models.entities import Driver, RevenueEvent, VerificationSample, VrpExport
from app.schemas.contracts import VrpBatch, VrpEntry


def generate_vrp_export(db: Session, tenant_id: str, city: str, period_start_utc: datetime, period_end_utc: datetime):
    drivers = db.query(Driver).filter_by(tenant_id=tenant_id, city=city).all()
    entries: list[VrpEntry] = []
    for d in drivers:
        revs = [float(x.gross_amount_eur) for x in db.query(RevenueEvent).filter(RevenueEvent.tenant_id == tenant_id, RevenueEvent.driver_id == d.id, RevenueEvent.ride_time_utc >= period_start_utc, RevenueEvent.ride_time_utc < period_end_utc).all()]
        entries.append(VrpEntry(driver_id=d.id, driver_display_name=d.display_name, trip_count=len(revs), revenue_gross_eur=round(sum(revs), 2)))

    basis = {'tenant_id': tenant_id, 'city': city, 'period_start_utc': period_start_utc.isoformat(), 'period_end_utc': period_end_utc.isoformat(), 'entries': [e.model_dump() for e in entries]}
    input_hash = hashlib.sha256(json.dumps(basis, sort_keys=True).encode()).hexdigest()
    batch = VrpBatch(tenant_id=tenant_id, city=city, period_start_utc=period_start_utc, period_end_utc=period_end_utc, entries=entries, input_hash=input_hash, generator_version='v1')
    poster = ExportPoster(Path(__file__).resolve().parents[4] / 'reports')
    out = poster.post(batch)

    for fmt, path in [('csv', out['csv_path']), ('json', out['json_path'])]:
        db.add(VrpExport(tenant_id=tenant_id, city=city, period_start_utc=period_start_utc, period_end_utc=period_end_utc, input_hash=input_hash, output_hash=out['output_hash'], generator_version='v1', format=fmt, artifact_path=path))
    db.commit()
    return out


def generate_verification_sample(db: Session, tenant_id: str, city: str, count: int = 2):
    drivers = db.query(Driver).filter_by(tenant_id=tenant_id, city=city).limit(count).all()
    now = datetime.now(timezone.utc)
    for d in drivers:
        db.add(VerificationSample(tenant_id=tenant_id, city=city, driver_id=d.id, sample_date_utc=now))
    db.commit()
