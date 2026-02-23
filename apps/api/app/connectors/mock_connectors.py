import csv
import json
from pathlib import Path

from app.connectors.interfaces import BoltConnector, CcsFuelConnector, RuptelaConnector, WhatsappConnector
from app.schemas.contracts import BoltEvent, BoltSession, CcsFuelTx, RuptelaOdometer, WhatsappMsg

DATA_DIR = Path(__file__).resolve().parents[4] / 'data' / 'sample'


class MockBoltConnector(BoltConnector):
    def fetch_ride_events(self) -> list[BoltEvent]:
        data = json.loads((DATA_DIR / 'bolt_events.json').read_text())
        return [BoltEvent(**e) for e in data['rides']]

    def fetch_sessions(self) -> list[BoltSession]:
        data = json.loads((DATA_DIR / 'bolt_events.json').read_text())
        return [BoltSession(**e) for e in data['sessions']]


class MockRuptelaConnector(RuptelaConnector):
    def fetch_odometer(self) -> list[RuptelaOdometer]:
        rows: list[RuptelaOdometer] = []
        with (DATA_DIR / 'ruptela_odometer.csv').open() as f:
            for row in csv.DictReader(f):
                rows.append(RuptelaOdometer(**row))
        return rows


class MockCcsFuelConnector(CcsFuelConnector):
    def fetch_transactions(self) -> list[CcsFuelTx]:
        rows: list[CcsFuelTx] = []
        with (DATA_DIR / 'ccs_fuel.csv').open() as f:
            for row in csv.DictReader(f):
                if row.get('liters') == '':
                    row['liters'] = None
                rows.append(CcsFuelTx(**row))
        return rows


class MockWhatsappConnector(WhatsappConnector):
    def fetch_messages(self) -> list[WhatsappMsg]:
        data = json.loads((DATA_DIR / 'whatsapp_messages.json').read_text())
        return [WhatsappMsg(**m) for m in data]
