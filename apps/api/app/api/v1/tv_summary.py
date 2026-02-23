from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import TvSummarySnapshot
from app.services.metrics import recompute_tv_snapshot

router = APIRouter(prefix='/tv', tags=['tv_summary'])


@router.get('/summary')
def get_summary(db: Session = Depends(get_db), tenant_id: str = 'softcore', force_recompute: bool = False):
    if force_recompute:
        return recompute_tv_snapshot(db, tenant_id)
    latest = db.query(TvSummarySnapshot).filter_by(tenant_id=tenant_id).order_by(TvSummarySnapshot.generated_at_utc.desc()).first()
    if latest:
        return latest.payload
    return recompute_tv_snapshot(db, tenant_id)
