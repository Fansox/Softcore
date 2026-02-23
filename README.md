# Softcore Fleet Operations OS (MVP scaffold)

## Stack
- Python 3.12 + FastAPI
- PostgreSQL
- Celery + Redis + Celery Beat
- SQLAlchemy 2.x + Alembic

## Run with Docker Compose
```bash
docker compose up --build
```

## URLs
- API health: `http://localhost:8000/health`
- TV JSON: `http://localhost:8000/v1/tv/summary`
- TV screen: `http://localhost:8000/static/tv.html?rotate=1`

## Key MVP modules
`/v1/vehicles`, `/v1/drivers`, `/v1/assignments`, `/v1/revenues`, `/v1/fuel_events`, `/v1/gps_odometer`, `/v1/tickets`, `/v1/alerts`, `/v1/anomalies`, `/v1/ingest_runs`, `/v1/audit_log`, `/v1/external_identities`, `/v1/verification_samples`, `/v1/tv/summary`, `/v1/vrp/exports`, `/v1/identity/quarantine`

## Celery jobs
- Bolt ingest: every 5 min
- Ruptela ingest: every 5 min
- CCS ingest: every 30 min
- TV snapshot recompute: every 5 min
- Daily anomaly scan
- Weekly executive brief stub to `/reports`

## Test
```bash
cd apps/api
pytest
```
