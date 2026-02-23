from sqlalchemy.orm import Session

from app.models.entities import AssignmentTimeline, Driver, FuelTransaction, GpsOdometerReading, RawEvent, RevenueEvent, Ticket, Vehicle
from app.services.identity import quarantine, resolve_driver, resolve_vehicle


def normalize_all(db: Session, tenant_id: str):
    events = db.query(RawEvent).filter_by(tenant_id=tenant_id).all()
    for raw in events:
        p = raw.payload_json
        if raw.source == 'bolt' and raw.event_type == 'ride':
            driver = resolve_driver(db, tenant_id, p['driver_display_name'], p['city'])
            vehicle = resolve_vehicle(db, tenant_id, p['vehicle_plate'], p['city'])
            if not driver:
                quarantine(db, tenant_id, 'bolt', 'driver', p['driver_display_name'], 'No exact city+name match')
                continue
            if not vehicle:
                quarantine(db, tenant_id, 'bolt', 'vehicle', p['vehicle_plate'], 'No exact city+plate match')
                continue
            exists = db.query(RevenueEvent).filter_by(tenant_id=tenant_id, driver_id=driver.id, vehicle_id=vehicle.id, ride_time_utc=p['event_time_utc'], gross_amount_eur=p['ride_revenue_gross_eur']).first()
            if not exists:
                db.add(RevenueEvent(tenant_id=tenant_id, driver_id=driver.id, vehicle_id=vehicle.id, city=p['city'], ride_time_utc=p['event_time_utc'], gross_amount_eur=p['ride_revenue_gross_eur']))
        elif raw.source == 'bolt' and raw.event_type == 'session':
            driver = resolve_driver(db, tenant_id, p['driver_display_name'], p['city'])
            vehicle = resolve_vehicle(db, tenant_id, p['vehicle_plate'], p['city'])
            if not driver or not vehicle:
                continue
            if p['event_type'] == 'online':
                db.add(AssignmentTimeline(tenant_id=tenant_id, driver_id=driver.id, vehicle_id=vehicle.id, start_time_utc=p['event_time_utc']))
            else:
                last = db.query(AssignmentTimeline).filter_by(tenant_id=tenant_id, driver_id=driver.id, vehicle_id=vehicle.id, end_time_utc=None).order_by(AssignmentTimeline.start_time_utc.desc()).first()
                if last:
                    last.end_time_utc = p['event_time_utc']
        elif raw.source == 'ruptela':
            vehicle = None
            if p.get('vehicle_plate'):
                vehicle = db.query(Vehicle).filter_by(tenant_id=tenant_id, plate=p['vehicle_plate']).first()
            db.add(GpsOdometerReading(tenant_id=tenant_id, vehicle_id=vehicle.id if vehicle else None, event_time_utc=p['event_time_utc'], odometer_km=p['odometer_km']))
        elif raw.source == 'ccs':
            driver = None
            if p.get('driver_display_name'):
                driver = db.query(Driver).filter_by(tenant_id=tenant_id, display_name=p['driver_display_name']).first()
            db.add(FuelTransaction(tenant_id=tenant_id, driver_id=driver.id if driver else None, station_branch=p['station_branch'], card_id=p['card_id'], event_time_utc=p['event_time_utc'], amount_eur=p['amount_eur'], liters=p.get('liters')))
        elif raw.source == 'whatsapp':
            text = p['text']
            typ = 'maintenance' if 'servis' in text.lower() else 'general'
            prio = 'high' if 'urgent' in text.lower() else 'normal'
            db.add(Ticket(tenant_id=tenant_id, type=typ, priority=prio, message=text))
    db.commit()
