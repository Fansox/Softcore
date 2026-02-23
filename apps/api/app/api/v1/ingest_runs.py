from app.api.v1.common import build_list_router
from app.models.entities import IngestRun

router = build_list_router('ingest_runs', IngestRun)
