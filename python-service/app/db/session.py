from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import get_settings

import os
settings = get_settings()

database_url = settings.database_url
if database_url.startswith("sqlite"):
    # Ensure absolute path for local testing consistency
    if "./dev.db" in database_url:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        db_path = os.path.join(base_dir, "dev.db")
        database_url = f"sqlite:///{db_path}"

engine_args = {"pool_pre_ping": True}
if database_url.startswith("sqlite"):
    engine_args["connect_args"] = {"check_same_thread": False}

engine = create_engine(database_url, **engine_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
