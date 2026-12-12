from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class RegisterInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    model_config = ConfigDict(from_attributes=True)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class EventInput(BaseModel):
    event_code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=180)
    venue: str = Field(min_length=2, max_length=180)
    category: str = Field(min_length=2, max_length=60)
    starts_at: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)

class EventUpdate(BaseModel):
    event_code: str | None = None
    name: str | None = None
    venue: str | None = None
    category: str | None = None
    starts_at: datetime | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

class EventOut(BaseModel):
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int
    model_config = ConfigDict(from_attributes=True)

class BookInput(BaseModel):
    tickets: int = Field(ge=1)

class AddSeatsInput(BaseModel):
    seats: int = Field(ge=1)

class BookingOut(BaseModel):
    id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: datetime
    status: str
    event: EventOut
    model_config = ConfigDict(from_attributes=True)
