from dataclasses import dataclass
from jinja2 import Environment
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from typing import Optional
import logging
import asyncio


@dataclass
class CeventOpsState:
    config: dict
    db_engine: Engine
    db_sessionmaker: sessionmaker
    logger: Optional[logging.Logger] = None  # <-- Add this!
    alert_queue: Optional[asyncio.Queue] = None  # <-- New queue
    # Add logger, scheduler, etc., as needed


def create_state(config: dict, db: dict, logger=None) -> CeventOpsState:
    maxsize = getattr(config.scheduler, "alert_queue_maxsize", 1000)
    return CeventOpsState(
        config=config,
        db_engine=db["engine"],
        db_sessionmaker=db["sessionmaker"],
        logger=logger,
        alert_queue=asyncio.Queue(maxsize=maxsize) # <-- Initialize here
    )
    