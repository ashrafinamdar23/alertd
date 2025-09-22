# app/config.py

from pydantic import BaseModel
from typing import Any, Optional
import yaml

class JWTSettings(BaseModel):
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

class SchedulerSettings(BaseModel):
    alert_processing_interval: Optional[int] = 60
    alert_queue_maxsize: Optional[int] = 1000
    max_concurrent_tasks: Optional[int] = 10  # ← new field
    processing_timeout: Optional[int] = 5

class AlertQueueSettings(BaseModel):
    max_concurrent_tasks: Optional[int] = 10  # ← new field
    processing_timeout: Optional[int] = 5

class ServerSettings(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000

class Settings(BaseModel):
    server: ServerSettings
    database: dict[str, Any]
    logging: dict[str, Any] = {}
    jwt: JWTSettings
    scheduler: SchedulerSettings = SchedulerSettings()
    alert_queue: AlertQueueSettings = AlertQueueSettings()

def load_config(path: str = "config.yaml") -> Settings:
    with open(path, "r") as f:
        raw = yaml.safe_load(f)
    return Settings(**raw)
