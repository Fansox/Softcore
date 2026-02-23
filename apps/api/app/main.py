from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1 import alerts, anomalies, assignments, audit_log, drivers, external_identities, fuel_events, gps_odometer, identity_quarantine, ingest_runs, revenues, tickets, tv_summary, vehicles, verification_samples, vrp_exports
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.database import Base, engine, SessionLocal
from app.services.bootstrap import seed_reference_data

configure_logging()
app = FastAPI(title=settings.app_name)

for r in [
    vehicles.router,
    drivers.router,
    assignments.router,
    revenues.router,
    fuel_events.router,
    gps_odometer.router,
    tickets.router,
    alerts.router,
    anomalies.router,
    ingest_runs.router,
    audit_log.router,
    external_identities.router,
    verification_samples.router,
    tv_summary.router,
    vrp_exports.router,
    identity_quarantine.router,
]:
    app.include_router(r, prefix=settings.api_prefix)

app.mount('/static', StaticFiles(directory='app/static'), name='static')


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.on_event('startup')
def startup():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_reference_data(db)
