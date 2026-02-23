from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = 'Softcore Fleet OS'
    api_prefix: str = '/v1'
    environment: str = 'dev'

    database_url: str = 'postgresql+psycopg2://softcore:softcore@postgres:5432/softcore'
    redis_url: str = 'redis://redis:6379/0'

    default_tenant_id: str = 'softcore'
    timezone: str = 'Europe/Bratislava'

    stale_bolt_minutes: int = 10
    stale_ruptela_minutes: int = 20
    stale_ccs_minutes: int = 120

    bolt_ingest_cron: str = '*/5 * * * *'
    ruptela_ingest_cron: str = '*/5 * * * *'
    ccs_ingest_cron: str = '*/30 * * * *'
    tv_snapshot_cron: str = '*/5 * * * *'


settings = Settings()
