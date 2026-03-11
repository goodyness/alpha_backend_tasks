from app.db.session import SessionLocal
from app.schemas.briefing import BriefingCreate, BriefingMetricCreate
from app.services.briefing_service import BriefingService

def test_db():
    db = SessionLocal()
    try:
        briefing_in = BriefingCreate(
            companyName="Apple Inc.",
            ticker="AAPL",
            sector="Technology",
            analystName="Jane Doe",
            summary="Strong Q4 earnings but facing supply chain headwinds.",
            recommendation="BUY",
            keyPoints=["Strong Q4 earnings driven by iPhone sales.", "Services revenue reached an all-time high."],
            risks=["Supply chain disruptions in Asia."],
            metrics=[BriefingMetricCreate(name="Revenue", value="119B")]
        )
        briefing = BriefingService.create_briefing(db, briefing_in)
        print("Success! Created briefing ID:", briefing.id)
    except Exception as e:
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_db()
