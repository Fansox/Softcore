# 02 Data Model

## Canonical entities
City, Vehicle, Driver, AssignmentTimeline, RevenueEvent, FuelTransaction, GpsOdometerReading, Ticket, Alert, AnomalyFlag, AuditLog, IngestRun, VerificationSample.

## External identities
`external_identities(tenant_id, source, entity_type, external_key, canonical_id, confidence_score, notes)` with strict linking and quarantine queue.

## Raw -> Normalized
- `raw_events` append-only with provenance and dedup hash.
- Normalized ops tables for drivers/vehicles/revenue/fuel/odometer/tickets.
- `tv_summary_snapshots` materialized every 5 minutes.

## AssignmentTimeline
Derived from Bolt online/offline sessions; supports swaps by closing/opening sessions per driver-vehicle pair.
