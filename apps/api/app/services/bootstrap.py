import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.entities import City, Driver, Tenant, Vehicle

DATA_DIR = Path(__file__).resolve().parents[4] / 'data' / 'sample'


def seed_reference_data(db: Session, tenant_id: str = 'softcore'):
    if not db.query(Tenant).filter_by(id=tenant_id).first():
        db.add(Tenant(id=tenant_id, name='Softcore'))
        db.commit()

    for c in ['Trenčín', 'Prievidza']:
        if not db.query(City).filter_by(tenant_id=tenant_id, name=c).first():
            db.add(City(tenant_id=tenant_id, name=c))
    db.commit()

    for item in json.loads((DATA_DIR / 'vehicles.json').read_text()):
        if not db.query(Vehicle).filter_by(tenant_id=item['tenant_id'], plate=item['plate']).first():
            db.add(Vehicle(**item))
    for item in json.loads((DATA_DIR / 'drivers.json').read_text()):
        if not db.query(Driver).filter_by(tenant_id=item['tenant_id'], display_name=item['display_name'], city=item['city']).first():
            db.add(Driver(**item))
    db.commit()
