import csv
import hashlib
import json
from pathlib import Path

from app.connectors.interfaces import VrpPoster
from app.schemas.contracts import VrpBatch


class ExportPoster(VrpPoster):
    def __init__(self, out_dir: Path):
        self.out_dir = out_dir
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def post(self, batch: VrpBatch) -> dict:
        stamp = f"{batch.city}_{batch.period_start_utc.date()}_{batch.period_end_utc.date()}"
        csv_path = self.out_dir / f"vrp_{stamp}.csv"
        json_path = self.out_dir / f"vrp_{stamp}.json"

        with csv_path.open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['driver_id', 'driver_display_name', 'vehicle_id', 'trip_count', 'revenue_gross_eur', 'notes'])
            writer.writeheader()
            for entry in batch.entries:
                writer.writerow(entry.model_dump())

        json_path.write_text(batch.model_dump_json(indent=2))
        output_hash = hashlib.sha256((csv_path.read_text() + json_path.read_text()).encode()).hexdigest()
        return {'csv_path': str(csv_path), 'json_path': str(json_path), 'output_hash': output_hash}


class ApiPoster(VrpPoster):
    def post(self, batch: VrpBatch) -> dict:
        return {'status': 'placeholder', 'message': 'API poster not implemented in MVP'}
