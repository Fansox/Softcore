from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db


def build_list_router(path: str, model):
    router = APIRouter(prefix=f'/{path}', tags=[path])

    @router.get('')
    def list_items(db: Session = Depends(get_db), tenant_id: str = 'softcore'):
        rows = db.query(model).filter_by(tenant_id=tenant_id).limit(200).all()
        return [{c.name: getattr(r, c.name) for c in model.__table__.columns} for r in rows]

    return router
