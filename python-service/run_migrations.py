import asyncio
import logging
import os

from sqlalchemy import create_engine
from app.db.base import Base

# Import all models so they are registered with Base metadata
from app.models.briefing import Briefing, BriefingPoint, BriefingRisk, BriefingMetric
from app.models.sample_item import SampleItem

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./dev.db")

def run_migrations():
    logger.info(f"Creating tables in database: {DATABASE_URL}")
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    logger.info("Tables created successfully.")
    Base.metadata.create_all(bind=engine)
    logger.info("Tables created successfully.")

if __name__ == "__main__":
    run_migrations()
