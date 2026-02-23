from celery import Celery

from app.core.config import settings

celery_app = Celery('softcore', broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.timezone = settings.timezone
celery_app.conf.enable_utc = True
celery_app.conf.beat_schedule = {
    'ingest-bolt': {'task': 'app.tasks.jobs.ingest_bolt_task', 'schedule': 300.0},
    'ingest-ruptela': {'task': 'app.tasks.jobs.ingest_ruptela_task', 'schedule': 300.0},
    'ingest-ccs': {'task': 'app.tasks.jobs.ingest_ccs_task', 'schedule': 1800.0},
    'ingest-whatsapp': {'task': 'app.tasks.jobs.ingest_whatsapp_task', 'schedule': 900.0},
    'tv-summary-snapshot': {'task': 'app.tasks.jobs.recompute_tv_task', 'schedule': 300.0},
    'daily-anomaly-scan': {'task': 'app.tasks.jobs.daily_anomaly_task', 'schedule': 86400.0},
    'weekly-brief-stub': {'task': 'app.tasks.jobs.weekly_brief_task', 'schedule': 604800.0},
}
