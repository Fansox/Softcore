from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.connectors.mock_connectors import MockBoltConnector, MockCcsFuelConnector, MockRuptelaConnector, MockWhatsappConnector
from app.models.entities import IngestRun, RawEvent
from app.services.helpers import dedup_hash


def _start_run(db: Session, tenant_id: str, source: str, idempotency_key: str, input_hash: str | None = None) -> IngestRun:
    run = IngestRun(tenant_id=tenant_id, source=source, idempotency_key=idempotency_key, input_hash=input_hash)
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


def _finish_run(db: Session, run: IngestRun, status: str, read: int, inserted: int, err: dict | None = None):
    run.status = status
    run.records_read = read
    run.records_inserted = inserted
    run.error_payload = err
    run.finished_at_utc = datetime.now(timezone.utc)
    db.commit()


def ingest_bolt(db: Session, tenant_id: str, idempotency_key: str):
    connector = MockBoltConnector()
    rides = connector.fetch_ride_events()
    sessions = connector.fetch_sessions()
    run = _start_run(db, tenant_id, 'bolt', idempotency_key)
    read = inserted = 0
    try:
        for event in rides + sessions:
            payload = event.model_dump(mode='json')
            raw = RawEvent(
                tenant_id=tenant_id,
                source='bolt',
                event_type='ride' if 'ride_revenue_gross_eur' in payload else 'session',
                dedup_key_hash=dedup_hash(payload),
                source_event_time_utc=event.event_time_utc,
                payload_json=payload,
                ingest_run_id=run.id,
                external_identifiers=payload.get('raw_external_ids', {}),
            )
            read += 1
            db.add(raw)
            try:
                db.commit()
                inserted += 1
            except IntegrityError:
                db.rollback()
        _finish_run(db, run, 'succeeded', read, inserted)
    except Exception as exc:
        db.rollback()
        _finish_run(db, run, 'failed', read, inserted, {'error': str(exc)})


def ingest_ruptela(db: Session, tenant_id: str, idempotency_key: str):
    connector = MockRuptelaConnector()
    events = connector.fetch_odometer()
    run = _start_run(db, tenant_id, 'ruptela', idempotency_key)
    read = inserted = 0
    for event in events:
        payload = event.model_dump(mode='json')
        raw = RawEvent(tenant_id=tenant_id, source='ruptela', event_type='odometer', dedup_key_hash=dedup_hash(payload), source_event_time_utc=event.event_time_utc, payload_json=payload, ingest_run_id=run.id, external_identifiers={'vehicle_external_key': payload.get('vehicle_external_key')})
        read += 1
        db.add(raw)
        try:
            db.commit(); inserted += 1
        except IntegrityError:
            db.rollback()
    _finish_run(db, run, 'succeeded', read, inserted)


def ingest_ccs(db: Session, tenant_id: str, idempotency_key: str):
    connector = MockCcsFuelConnector()
    events = connector.fetch_transactions()
    run = _start_run(db, tenant_id, 'ccs', idempotency_key)
    read = inserted = 0
    for event in events:
        payload = event.model_dump(mode='json')
        raw = RawEvent(tenant_id=tenant_id, source='ccs', event_type='fuel', dedup_key_hash=dedup_hash(payload), source_event_time_utc=event.event_time_utc, payload_json=payload, ingest_run_id=run.id, external_identifiers={'driver_external_key': payload.get('driver_external_key'), 'card_id': payload.get('card_id')})
        read += 1
        db.add(raw)
        try:
            db.commit(); inserted += 1
        except IntegrityError:
            db.rollback()
    _finish_run(db, run, 'succeeded', read, inserted)


def ingest_whatsapp(db: Session, tenant_id: str, idempotency_key: str):
    connector = MockWhatsappConnector()
    events = connector.fetch_messages()
    run = _start_run(db, tenant_id, 'whatsapp', idempotency_key)
    read = inserted = 0
    for event in events:
        payload = event.model_dump(mode='json')
        raw = RawEvent(tenant_id=tenant_id, source='whatsapp', event_type='message', dedup_key_hash=dedup_hash(payload), source_event_time_utc=event.event_time_utc, payload_json=payload, ingest_run_id=run.id, external_identifiers={'sender': payload.get('sender')})
        read += 1
        db.add(raw)
        try:
            db.commit(); inserted += 1
        except IntegrityError:
            db.rollback()
    _finish_run(db, run, 'succeeded', read, inserted)
