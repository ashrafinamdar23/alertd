# app/config/loader.py

import yaml
from pydantic import BaseModel
from typing import Any, Dict

class ServerSettings(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000

class Settings(BaseModel):
    server: ServerSettings
    database: Dict[str, Any]
    logging: Dict[str, Any] = {}

def load_config(path: str = "config.yaml") -> Settings:
    """
    Load YAML config as a strongly-typed Settings object.
    """
    with open(path, "r") as f:
        raw = yaml.safe_load(f)
    return Settings(**raw)