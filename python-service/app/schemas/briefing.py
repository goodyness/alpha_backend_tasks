from datetime import datetime
from typing import Any, List, Optional, Annotated
from pydantic import BaseModel, ConfigDict, Field, field_validator


class BriefingMetricBase(BaseModel):
    name: str = Field(..., max_length=100)
    value: str = Field(..., max_length=100)


class BriefingMetricCreate(BriefingMetricBase):
    pass


class BriefingMetricRead(BriefingMetricBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class BriefingBase(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
    )
    companyName: str
    ticker: str
    sector: str
    analystName: str
    summary: str
    recommendation: str

    @field_validator("ticker")
    @classmethod
    def normalize_ticker(cls, v: str) -> str:
        return v.upper()


class BriefingCreate(BriefingBase):
    keyPoints: List[str] = Field(..., min_length=2)
    risks: List[str] = Field(..., min_length=1)
    metrics: List[BriefingMetricCreate] = Field(default_factory=list)

    @field_validator("metrics")
    @classmethod
    def validate_metrics_unique(cls, v):
        if v:
            names = [m.name for m in v]
            if len(names) != len(set(names)):
                raise ValueError("Metric names must be unique within a briefing")
        return v


class BriefingRead(BriefingBase):
    id: int
    is_generated: bool
    created_at: datetime
    updated_at: datetime
    keyPoints: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    metrics: List[BriefingMetricRead] = Field(default_factory=list)

    model_config = ConfigDict(populate_by_name=True)
