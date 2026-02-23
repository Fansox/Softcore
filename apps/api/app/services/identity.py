from sqlalchemy.orm import Session

from app.models.entities import Driver, IdentityQuarantine, Vehicle


def resolve_driver(db: Session, tenant_id: str, display_name: str, city: str) -> Driver | None:
    return db.query(Driver).filter_by(tenant_id=tenant_id, display_name=display_name, city=city).one_or_none()


def resolve_vehicle(db: Session, tenant_id: str, plate: str, city: str) -> Vehicle | None:
    return db.query(Vehicle).filter_by(tenant_id=tenant_id, plate=plate, city=city).one_or_none()


def quarantine(db: Session, tenant_id: str, source: str, entity_type: str, key: str, reason: str, confidence: float = 0.0):
    q = IdentityQuarantine(
        tenant_id=tenant_id,
        source=source,
        entity_type=entity_type,
        unresolved_key=key,
        reason=reason,
        confidence_score=confidence,
        suggested_candidates={},
    )
    db.add(q)
