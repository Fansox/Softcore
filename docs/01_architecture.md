# 01 Architecture

## Layers
1. Data ingestion (raw append-only, idempotent)
2. Rules/automation (normalization, identity, anomalies, VRP sampling)
3. Reporting/alerting (materialized TV snapshot)
4. Workflow + AI-ready extension points (ticketing, compliance, future assistants)

## Bounded contexts
- Ingest
- Normalize/Identity
- Metrics
- Workflow (Tickets/VRP/Verification)
- API
- UI (TV)

## Responsibility matrix
- API: reads, owner approvals, VRP export trigger, health
- Celery: ingest, normalize, metrics materialization, anomaly scan, weekly brief

## Diagram
`Sources -> Connectors -> raw_events/raw_* -> normalize -> operational tables -> tv_summary_snapshots -> API/UI`
