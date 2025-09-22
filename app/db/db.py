# app/db/db.py

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import sessionmaker
from typing import Any, Dict


def build_connection_url(db_config: Dict[str, Any]) -> str:
    db_type = db_config.get("type", "mysql")
    user = db_config["user"]
    password = db_config["password"]
    host = db_config["host"]
    port = db_config["port"]
    name = db_config["name"]

    if db_type == "mysql":
        return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}"
    elif db_type == "postgres":
        return f"postgresql://{user}:{password}@{host}:{port}/{name}"
    else:
        raise ValueError(f"Unsupported database type: {db_type}")


def init_db(db_config: Dict[str, Any]):
    url = build_connection_url(db_config)
    engine = create_engine(url, pool_pre_ping=True)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    return {
        "engine": engine,
        "sessionmaker": SessionLocal
    }


# Optional session factory, if needed
def get_session(engine: Engine):
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()