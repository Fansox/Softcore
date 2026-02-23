# 03 Integrations
- BoltConnector: ride + session events.
- RuptelaConnector: odometer telemetry.
- CcsFuelConnector: fuel transactions, liters optional.
- WhatsappConnector: stub to ticket creation.
- VrpPoster: ExportPoster (CSV primary, JSON secondary), ApiPoster placeholder, RpaPoster documented fallback.

## Dedup keys (tenant-scoped)
- Bolt: ride_id/session_id if present else hash(event_time+driver+vehicle+amount/event_type).
- Ruptela: hash(event_time+vehicle+odometer).
- CCS: tx_id if present else hash(timestamp+card+amount+branch).
- WhatsApp: message_id if present else hash(timestamp+sender+text).
- VRP exports: input_hash + period + city + generator_version.
