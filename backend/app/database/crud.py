from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database.models import Lead
from app.database.schemas import LeadCreate


def normalize_priority(score: str) -> str:
    value = (score or "").strip().lower()
    if value == "high":
        return "High"
    if value == "medium":
        return "Medium"
    if value == "low":
        return "Low"
    return "Medium"


def create_lead(db: Session, payload: LeadCreate, score: str, generated_email: str, status: str = "new") -> Lead:
    destination = f"{payload.continent} | {payload.country} | {payload.place_or_hotel}"
    travel_preferences = ", ".join(payload.preferences)
    if payload.include_flights and payload.flight_details:
        travel_preferences = (
            travel_preferences + f" | Flights: {payload.flight_details.airport_name} ({payload.flight_details.flight_class})"
        ).strip(" |")

    travelers = f"Adults: {payload.adults}, Children: {payload.children}"
    travel_dates = f"{payload.travel_month_year}, {payload.nights} nights"

    lead = Lead(
        title=payload.title,
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=str(payload.email),
        phone=payload.phone,
        destination=destination,
        travel_preferences=travel_preferences,
        budget=payload.budget,
        travelers=travelers,
        travel_dates=travel_dates,
        message=payload.special_requests,
        score=normalize_priority(score),
        generated_email=generated_email,
        status=status,
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


def get_leads(db: Session, limit: int = 100) -> list[Lead]:
    return db.query(Lead).order_by(Lead.created_at.desc()).limit(limit).all()


def get_stats(db: Session) -> dict:
    total = db.query(func.count(Lead.id)).scalar() or 0
    high = db.query(func.count(Lead.id)).filter(func.lower(Lead.score) == "high").scalar() or 0
    medium = db.query(func.count(Lead.id)).filter(func.lower(Lead.score) == "medium").scalar() or 0
    low = db.query(func.count(Lead.id)).filter(func.lower(Lead.score) == "low").scalar() or 0
    converted = db.query(func.count(Lead.id)).filter(Lead.status == "converted").scalar() or 0

    conversion_rate = (converted / total * 100.0) if total else 0.0
    return {
        "total_leads": total,
        "high": high,
        "medium": medium,
        "low": low,
        "converted": converted,
        "conversion_rate": round(conversion_rate, 2),
    }
