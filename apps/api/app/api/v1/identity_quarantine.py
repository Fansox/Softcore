from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_role
from app.models.entities import AuditLog, ExternalIdentity, IdentityQuarantine

router = APIRouter(prefix='/identity/quarantine', tags=['identity_quarantine'])


@router.get('')
def list_quarantine(db: Session = Depends(get_db), tenant_id: str = 'softcore'):
    rows = db.query(IdentityQuarantine).filter_by(tenant_id=tenant_id).all()
    return [{c.name: getattr(r, c.name) for c in r.__table__.columns} for r in rows]


@router.post('/{item_id}/approve')
def approve_quarantine(item_id: int, canonical_type: str, canonical_id: str, actor: str = 'owner', role: str = Depends(require_role('owner')), db: Session = Depends(get_db), tenant_id: str = 'softcore'):
    row = db.query(IdentityQuarantine).filter_by(id=item_id, tenant_id=tenant_id).one_or_none()
    if not row:
        raise HTTPException(404, 'Not found')
    before = {'status': row.status}
    row.status = 'approved'
    db.add(ExternalIdentity(tenant_id=tenant_id, source=row.source, entity_type=row.entity_type, external_key=row.unresolved_key, canonical_type=canonical_type, canonical_id=canonical_id, confidence_score=1.0, notes='Manual approval from quarantine'))
    db.add(AuditLog(tenant_id=tenant_id, actor=actor, action='identity_quarantine_approved', entity_type='identity_quarantine', entity_id=str(row.id), before=before, after={'status': row.status, 'canonical_type': canonical_type, 'canonical_id': canonical_id}))
    db.commit()
    return {'status': 'ok'}
