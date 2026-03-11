from datetime import datetime
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.briefing import Briefing, BriefingPoint, BriefingRisk, BriefingMetric
from app.schemas.briefing import BriefingCreate, BriefingRead, BriefingMetricRead


class BriefingService:
    @staticmethod
    def create_briefing(db: Session, briefing_in: BriefingCreate) -> BriefingRead:
        db_briefing = Briefing(
            company_name=briefing_in.companyName,
            ticker=briefing_in.ticker,
            sector=briefing_in.sector,
            analyst_name=briefing_in.analystName,
            summary=briefing_in.summary,
            recommendation=briefing_in.recommendation,
        )
        db.add(db_briefing)
        db.flush()  # Get ID

        # Add points
        for i, content in enumerate(briefing_in.keyPoints):
            point = BriefingPoint(briefing_id=db_briefing.id, content=content, display_order=i)
            db.add(point)

        # Add risks
        for i, content in enumerate(briefing_in.risks):
            risk = BriefingRisk(briefing_id=db_briefing.id, content=content, display_order=i)
            db.add(risk)

        # Add metrics
        if briefing_in.metrics:
            for metric_in in briefing_in.metrics:
                metric = BriefingMetric(
                    briefing_id=db_briefing.id,
                    name=metric_in.name,
                    value=metric_in.value
                )
                db.add(metric)

        db.commit()
        db.refresh(db_briefing)
        
        # Manual mapping to BriefingRead
        return BriefingService._map_to_read(db_briefing)

    @staticmethod
    def get_briefing(db: Session, briefing_id: int) -> Optional[BriefingRead]:
        db_briefing = db.get(Briefing, briefing_id)
        if not db_briefing:
            return None
        return BriefingService._map_to_read(db_briefing)

    @staticmethod
    def mark_as_generated(db: Session, briefing_id: int) -> None:
        db_briefing = db.get(Briefing, briefing_id)
        if db_briefing:
            db_briefing.is_generated = True
            db.commit()

    @staticmethod
    def _map_to_read(db_briefing: Briefing) -> BriefingRead:
        return BriefingRead(
            id=db_briefing.id,
            companyName=db_briefing.company_name,
            ticker=db_briefing.ticker,
            sector=db_briefing.sector,
            analystName=db_briefing.analyst_name,
            summary=db_briefing.summary,
            recommendation=db_briefing.recommendation,
            is_generated=db_briefing.is_generated,
            created_at=db_briefing.created_at,
            updated_at=db_briefing.updated_at,
            keyPoints=[p.content for p in db_briefing.points],
            risks=[r.content for r in db_briefing.risks],
            metrics=[BriefingMetricRead.model_validate(m) for m in db_briefing.metrics]
        )


class BriefingFormatter:
    @staticmethod
    def transform_to_report_view(briefing: Briefing) -> dict:
        """Transforms stored database records into a report-friendly view model."""
        
        # Sort points and risks by display_order
        sorted_points = sorted(briefing.points, key=lambda p: p.display_order)
        sorted_risks = sorted(briefing.risks, key=lambda r: r.display_order)
        
        # Format metrics (they are already unique by schema validation)
        formatted_metrics = [
            {"name": m.name, "value": m.value} for m in briefing.metrics
        ]

        return {
            "title": f"Internal Briefing Report: {briefing.company_name} ({briefing.ticker})",
            "companyName": briefing.company_name,
            "ticker": briefing.ticker,
            "sector": briefing.sector,
            "analystName": briefing.analyst_name,
            "summary": briefing.summary,
            "recommendation": briefing.recommendation,
            "keyPoints": [p.content for p in sorted_points],
            "risks": [r.content for r in sorted_risks],
            "metrics": formatted_metrics,
            "generatedTimestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "footer": f"This report was generated for internal use by {briefing.analyst_name}."
        }
