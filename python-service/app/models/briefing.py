from __future__ import annotations
from datetime import datetime

from sqlalchemy import DateTime, String, ForeignKey, func, Integer, Column, Boolean
from sqlalchemy.orm import relationship

from app.db.base import Base


class Briefing(Base):
    __tablename__ = "briefings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String(255), nullable=False)
    ticker = Column(String(20), nullable=False)
    sector = Column(String(100), nullable=False)
    analyst_name = Column(String(100), nullable=False)
    summary = Column(String, nullable=False)
    recommendation = Column(String, nullable=False)
    is_generated = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    points = relationship("BriefingPoint", back_populates="briefing", cascade="all, delete-orphan")
    risks = relationship("BriefingRisk", back_populates="briefing", cascade="all, delete-orphan")
    metrics = relationship("BriefingMetric", back_populates="briefing", cascade="all, delete-orphan")


class BriefingPoint(Base):
    __tablename__ = "briefing_points"

    id = Column(Integer, primary_key=True, autoincrement=True)
    briefing_id = Column(Integer, ForeignKey("briefings.id", ondelete="CASCADE"), nullable=False)
    content = Column(String, nullable=False)
    display_order = Column(Integer, default=0, nullable=False)

    briefing = relationship("Briefing", back_populates="points")


class BriefingRisk(Base):
    __tablename__ = "briefing_risks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    briefing_id = Column(Integer, ForeignKey("briefings.id", ondelete="CASCADE"), nullable=False)
    content = Column(String, nullable=False)
    display_order = Column(Integer, default=0, nullable=False)

    briefing = relationship("Briefing", back_populates="risks")


class BriefingMetric(Base):
    __tablename__ = "briefing_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    briefing_id = Column(Integer, ForeignKey("briefings.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    value = Column(String(100), nullable=False)

    briefing = relationship("Briefing", back_populates="metrics")
