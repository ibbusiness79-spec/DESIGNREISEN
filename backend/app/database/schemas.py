from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class FlightDetails(BaseModel):
    airport_name: str | None = None
    flight_class: str | None = None


class LeadCreate(BaseModel):
    continent: str = Field(min_length=2)
    country: str = Field(min_length=2)
    place_or_hotel: str = Field(min_length=2)

    request_quote: bool = True
    include_flights: bool = False
    flight_details: FlightDetails | None = None
    preferences: list[str] = Field(default_factory=list)

    budget: str = Field(min_length=1)
    adults: int = Field(ge=1)
    children: int = Field(ge=0)
    travel_month_year: str = Field(min_length=3)
    nights: int = Field(ge=1)

    title: Literal["Mr.", "Mrs.", "Ms."]
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    email: EmailStr
    phone: str = Field(min_length=5)

    special_requests: str | None = ""
