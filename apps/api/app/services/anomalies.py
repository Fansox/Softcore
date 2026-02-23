from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.entities import AnomalyFlag, Driver, FuelTransaction, RevenueEvent


def run_weekly_fuel_spike_rule(db: Session, tenant_id: str):
    now = datetime.now(timezone.utc)
    start_this = now - timedelta(days=7)
    start_prev = now - timedelta(days=14)

    drivers = db.query(Driver).filter_by(tenant_id=tenant_id).all()
    for d in drivers:
        fuel_this = float(db.query(func.coalesce(func.sum(FuelTransaction.amount_eur), 0)).filter(FuelTransaction.tenant_id == tenant_id, FuelTransaction.driver_id == d.id, FuelTransaction.event_time_utc >= start_this).scalar())
        fuel_prev = float(db.query(func.coalesce(func.sum(FuelTransaction.amount_eur), 0)).filter(FuelTransaction.tenant_id == tenant_id, FuelTransaction.driver_id == d.id, FuelTransaction.event_time_utc >= start_prev, FuelTransaction.event_time_utc < start_this).scalar())
        rev_this = float(db.query(func.coalesce(func.sum(RevenueEvent.gross_amount_eur), 0)).filter(RevenueEvent.tenant_id == tenant_id, RevenueEvent.driver_id == d.id, RevenueEvent.ride_time_utc >= start_this).scalar())
        rev_prev = float(db.query(func.coalesce(func.sum(RevenueEvent.gross_amount_eur), 0)).filter(RevenueEvent.tenant_id == tenant_id, RevenueEvent.driver_id == d.id, RevenueEvent.ride_time_utc >= start_prev, RevenueEvent.ride_time_utc < start_this).scalar())
        if fuel_prev > 0 and rev_prev > 0:
            fuel_growth = (fuel_this - fuel_prev) / fuel_prev
            rev_growth = (rev_this - rev_prev) / rev_prev
            if fuel_growth > 0.35 and rev_growth < 0.1:
                db.add(AnomalyFlag(tenant_id=tenant_id, rule_name='fuel_spend_spike_vs_revenue_wow', entity_type='driver', entity_id=str(d.id), explanation='Fuel spend grew materially faster than revenue week-over-week.', evidence={'fuel_this': fuel_this, 'fuel_prev': fuel_prev, 'rev_this': rev_this, 'rev_prev': rev_prev}))
    db.commit()
