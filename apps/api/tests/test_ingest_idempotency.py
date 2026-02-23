from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.services.bootstrap import seed_reference_data
from app.services.ingest import ingest_bolt
from app.services.normalize import normalize_all
from app.models.entities import RawEvent, RevenueEvent


def setup_db():
    engine = create_engine('sqlite+pysqlite:///:memory:', future=True)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, future=True)
    return Session()


def test_idempotent_raw_ingest():
    db = setup_db()
    seed_reference_data(db)
    ingest_bolt(db, 'softcore', 'same-key-1')
    count1 = db.query(RawEvent).count()
    # replay same events with different run key should still dedup on raw unique hash
    ingest_bolt(db, 'softcore', 'same-key-2')
    count2 = db.query(RawEvent).count()
    assert count1 == count2


def test_replay_normalization_from_raw():
    db = setup_db()
    seed_reference_data(db)
    ingest_bolt(db, 'softcore', 'key-1')
    normalize_all(db, 'softcore')
    first = db.query(RevenueEvent).count()
    db.query(RevenueEvent).delete()
    db.commit()
    normalize_all(db, 'softcore')
    second = db.query(RevenueEvent).count()
    assert first == second
