import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import get_db
from app.db.base import Base

# Setup test database
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_create_briefing(client):
    payload = {
        "companyName": "Acme Holdings",
        "ticker": "acme",  # Should be normalized to ACME
        "sector": "Industrial Technology",
        "analystName": "Jane Doe",
        "summary": "Acme is benefiting from strong enterprise demand.",
        "recommendation": "Monitor for margin expansion.",
        "keyPoints": [
            "Revenue grew 18% year-over-year.",
            "Management raised full-year guidance."
        ],
        "risks": [
            "Top two customers account for 41% of total revenue."
        ],
        "metrics": [
            {"name": "Revenue Growth", "value": "18%"},
            {"name": "Operating Margin", "value": "22.4%"}
        ]
    }
    response = client.post("/briefings/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["companyName"] == "Acme Holdings"
    assert data["ticker"] == "ACME"  # Normalized
    assert len(data["keyPoints"]) == 2
    assert len(data["risks"]) == 1
    assert len(data["metrics"]) == 2


def test_create_briefing_validation_error(client):
    # Missing required fields and too few key points
    payload = {
        "companyName": "Acme",
        "ticker": "ACME",
        "sector": "Tech",
        "analystName": "Jane",
        "summary": "Test",
        "recommendation": "Buy",
        "keyPoints": ["Only one point"],  # Need at least 2
        "risks": []  # Need at least 1
    }
    response = client.post("/briefings/", json=payload)
    assert response.status_code == 422


def test_generate_and_get_html(client):
    # 1. Create
    payload = {
        "companyName": "Acme Holdings",
        "ticker": "ACME",
        "sector": "Industrial Technology",
        "analystName": "Jane Doe",
        "summary": "Summary",
        "recommendation": "Rec",
        "keyPoints": ["Point 1", "Point 2"],
        "risks": ["Risk 1"]
    }
    create_res = client.post("/briefings/", json=payload)
    briefing_id = create_res.json()["id"]

    # 2. Try fetching HTML before generation (should fail)
    html_res = client.get(f"/briefings/{briefing_id}/html")
    assert html_res.status_code == 400

    # 3. Generate
    gen_res = client.post(f"/briefings/{briefing_id}/generate")
    assert gen_res.status_code == 200

    # 4. Fetch HTML
    html_res = client.get(f"/briefings/{briefing_id}/html")
    assert html_res.status_code == 200
    assert "text/html" in html_res.headers["content-type"]
    assert "Acme Holdings" in html_res.text
    assert "Point 1" in html_res.text
