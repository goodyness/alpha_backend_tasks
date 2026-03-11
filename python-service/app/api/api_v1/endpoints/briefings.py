from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import HTMLResponse
from jinja2 import Environment, FileSystemLoader
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.briefing import BriefingCreate, BriefingRead
from app.services.briefing_service import BriefingService, BriefingFormatter

router = APIRouter()

# Setup Jinja2 environment
templates = Environment(loader=FileSystemLoader("app/templates"))

@router.post("/", response_model=BriefingRead, status_code=201)
def create_briefing(
    *,
    db: Session = Depends(get_db),
    briefing_in: BriefingCreate
) -> Any:
    """Create a new briefing."""
    return BriefingService.create_briefing(db, briefing_in)


@router.get("/{id}", response_model=BriefingRead)
def get_briefing(
    *,
    db: Session = Depends(get_db),
    id: int
) -> Any:
    """Retrieve a single briefing."""
    briefing = BriefingService.get_briefing(db, id)
    if not briefing:
        raise HTTPException(status_code=404, detail="Briefing not found")
    return briefing


@router.post("/{id}/generate")
def generate_report(
    *,
    db: Session = Depends(get_db),
    id: int
) -> Any:
    """Generate a report for an existing briefing and mark it as generated."""
    briefing = BriefingService.get_briefing(db, id)
    if not briefing:
        raise HTTPException(status_code=404, detail="Briefing not found")
    
    BriefingService.mark_as_generated(db, id)
    return {"message": "Report generated successfully", "id": id}


@router.get("/{id}/html", response_class=HTMLResponse)
def get_briefing_html(
    *,
    db: Session = Depends(get_db),
    id: int
) -> Any:
    """Returns the generated HTML for a briefing."""
    # We need the DB object for the formatter
    from app.models.briefing import Briefing
    db_briefing = db.get(Briefing, id)
    if not db_briefing:
        raise HTTPException(status_code=404, detail="Briefing not found")
    
    if not db_briefing.is_generated:
        raise HTTPException(status_code=400, detail="Report has not been generated yet. Call /generate first.")

    report_view = BriefingFormatter.transform_to_report_view(db_briefing)
    template = templates.get_template("report.html")
    html_content = template.render(report=report_view)
    
    return HTMLResponse(content=html_content)
