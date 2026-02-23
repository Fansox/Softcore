from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_role
from app.models.entities import VrpExport
from app.services.vrp import generate_verification_sample, generate_vrp_export

router = APIRouter(prefix='/vrp/exports', tags=['vrp_exports'])


@router.get('')
def list_exports(db: Session = Depends(get_db), tenant_id: str = 'softcore'):
    rows = db.query(VrpExport).filter_by(tenant_id=tenant_id).order_by(VrpExport.id.desc()).all()
    return [{c.name: getattr(r, c.name) for c in r.__table__.columns} for r in rows]


@router.post('/generate')
def generate(city: str, role: str = Depends(require_role('owner')), db: Session = Depends(get_db), tenant_id: str = 'softcore'):
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=1)
    out = generate_vrp_export(db, tenant_id, city, start, now)
    generate_verification_sample(db, tenant_id, city, 2)
    return out
