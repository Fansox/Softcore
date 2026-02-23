from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.entities import AssignmentTimeline, FuelTransaction, IngestRun, RevenueEvent, TvSummarySnapshot


def _window(now_local: datetime):
    day_start = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = day_start - timedelta(days=now_local.weekday())
    month_start = day_start.replace(day=1)
    return day_start, week_start, month_start


def recompute_tv_snapshot(db: Session, tenant_id: str):
    tz = ZoneInfo(settings.timezone)
    now_utc = datetime.now(timezone.utc)
    now_local = now_utc.astimezone(tz)
    day_start, week_start, month_start = _window(now_local)

    def to_utc(dt: datetime): return dt.astimezone(timezone.utc)

    cities = ['Trenčín', 'Prievidza']
    revenue_city = {}
    for city in cities:
        revenue_city[city] = {
            'day': float(db.query(func.coalesce(func.sum(RevenueEvent.gross_amount_eur), 0)).filter(RevenueEvent.tenant_id == tenant_id, RevenueEvent.city == city, RevenueEvent.ride_time_utc >= to_utc(day_start)).scalar()),
            'week': float(db.query(func.coalesce(func.sum(RevenueEvent.gross_amount_eur), 0)).filter(RevenueEvent.tenant_id == tenant_id, RevenueEvent.city == city, RevenueEvent.ride_time_utc >= to_utc(week_start)).scalar()),
            'month': float(db.query(func.coalesce(func.sum(RevenueEvent.gross_amount_eur), 0)).filter(RevenueEvent.tenant_id == tenant_id, RevenueEvent.city == city, RevenueEvent.ride_time_utc >= to_utc(month_start)).scalar()),
        }
    fuel = {
        'day': float(db.query(func.coalesce(func.sum(FuelTransaction.amount_eur), 0)).filter(FuelTransaction.tenant_id == tenant_id, FuelTransaction.event_time_utc >= to_utc(day_start)).scalar()),
        'week': float(db.query(func.coalesce(func.sum(FuelTransaction.amount_eur), 0)).filter(FuelTransaction.tenant_id == tenant_id, FuelTransaction.event_time_utc >= to_utc(week_start)).scalar()),
        'month': float(db.query(func.coalesce(func.sum(FuelTransaction.amount_eur), 0)).filter(FuelTransaction.tenant_id == tenant_id, FuelTransaction.event_time_utc >= to_utc(month_start)).scalar()),
    }
    active_now = db.query(AssignmentTimeline).filter_by(tenant_id=tenant_id, end_time_utc=None).count()

    freshness = {}
    for src, lim in [('bolt', settings.stale_bolt_minutes), ('ruptela', settings.stale_ruptela_minutes), ('ccs', settings.stale_ccs_minutes)]:
        last = db.query(func.max(IngestRun.finished_at_utc)).filter(IngestRun.tenant_id == tenant_id, IngestRun.source == src, IngestRun.status == 'succeeded').scalar()
        stale = True if not last else (now_utc - last).total_seconds() / 60 > lim
        freshness[src] = {'last_ingest_utc': last.isoformat() if last else None, 'stale': stale, 'threshold_minutes': lim}

    snapshot = {
        'generated_at_utc': now_utc.isoformat(),
        'revenue_by_city': revenue_city,
        'fuel_spend_eur': fuel,
        'active_drivers_now': active_now,
        'freshness': freshness,
    }
    db.add(TvSummarySnapshot(tenant_id=tenant_id, payload=snapshot))
    db.commit()
    return snapshot
