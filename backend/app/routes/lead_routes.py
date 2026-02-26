from fastapi import APIRouter, Depends, HTTPException
from openai import AuthenticationError
from sqlalchemy.orm import Session
from app.database import crud
from app.database.models import Lead
from app.database.schemas import LeadCreate
from app.database.session import get_db
from app.services.lead_service import LeadAutomationService


router = APIRouter(tags=["Leads"])
automation_service = LeadAutomationService()


@router.post("/new-lead")
def create_new_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    try:
        score, generated_email, status = automation_service.process(payload.model_dump())
        lead = crud.create_lead(db, payload, score, generated_email, status)
        return {
            "id": lead.id,
            "score": lead.score,
            "status": lead.status,
            "generated_email": lead.generated_email,
            "message": "Lead processed successfully",
        }
    except AuthenticationError:
        raise HTTPException(status_code=401, detail="Invalid OpenAI API key. Update OPENAI_API_KEY in backend/.env.")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        error_text = str(exc).lower()
        if "api key" in error_text or "unauthorized" in error_text or "permission denied" in error_text:
            raise HTTPException(status_code=401, detail="Invalid LLM API key. Check OPENAI_API_KEY/GOOGLE_API_KEY in backend/.env.")
        raise HTTPException(status_code=500, detail=f"Lead processing failed: {exc}")


@router.get("/leads")
def list_leads(db: Session = Depends(get_db), limit: int = 100):
    leads: list[Lead] = crud.get_leads(db, limit=limit)
    return [
        {
            "id": lead.id,
            "title": lead.title,
            "first_name": lead.first_name,
            "last_name": lead.last_name,
            "email": lead.email,
            "phone": lead.phone,
            "destination": lead.destination,
            "travel_preferences": lead.travel_preferences,
            "budget": lead.budget,
            "travelers": lead.travelers,
            "travel_dates": lead.travel_dates,
            "message": lead.message,
            "score": crud.normalize_priority(lead.score),
            "generated_email": lead.generated_email,
            "status": lead.status,
            "created_at": lead.created_at.isoformat(),
        }
        for lead in leads
    ]


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    return crud.get_stats(db)
