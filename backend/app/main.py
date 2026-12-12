from datetime import datetime, timezone
from fastapi import Depends, FastAPI, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload
import jwt

from .database import Base, engine, get_db
from .models import Booking, Event, User
from .schemas import AddSeatsInput, BookInput, BookingOut, EventInput, EventOut, EventUpdate, RegisterInput, TokenOut, UserOut
from .security import ALGORITHM, SECRET_KEY, create_access_token, hash_password, verify_password

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Event Ticket Booking API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def utc(value: datetime) -> datetime:
    """SQLite may return naive datetimes; interpret stored values as UTC."""
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired authentication token")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user

def admin_user(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return user

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/auth/register", response_model=UserOut, status_code=201)
def register(data: RegisterInput, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email)):
        raise HTTPException(status_code=409, detail="Email is already registered")
    user = User(name=data.name, email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post("/api/auth/login", response_model=TokenOut)
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == username))
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return {"access_token": create_access_token(str(user.id)), "token_type": "bearer"}

@app.get("/api/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

@app.get("/api/events", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    now = datetime.now(timezone.utc)
    return db.scalars(select(Event).where(Event.starts_at > now).order_by(Event.starts_at)).all()

@app.get("/api/events/search", response_model=list[EventOut])
def search_events(name: str | None = None, venue: str | None = None, category: str | None = None,
                  date_from: datetime | None = None, date_to: datetime | None = None,
                  min_price: float | None = Query(default=None, ge=0), max_price: float | None = Query(default=None, ge=0),
                  db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(Event).where(Event.starts_at > datetime.now(timezone.utc))
    if name: stmt = stmt.where(Event.name.ilike(f"%{name}%"))
    if venue: stmt = stmt.where(Event.venue.ilike(f"%{venue}%"))
    if category: stmt = stmt.where(Event.category.ilike(f"%{category}%"))
    if date_from: stmt = stmt.where(Event.starts_at >= date_from)
    if date_to: stmt = stmt.where(Event.starts_at <= date_to)
    if min_price is not None: stmt = stmt.where(Event.ticket_price >= min_price)
    if max_price is not None: stmt = stmt.where(Event.ticket_price <= max_price)
    return db.scalars(stmt.order_by(Event.starts_at)).all()

@app.post("/api/events", response_model=EventOut, status_code=201)
def create_event(data: EventInput, db: Session = Depends(get_db), admin: User = Depends(admin_user)):
    if db.scalar(select(Event).where(Event.event_code == data.event_code)):
        raise HTTPException(status_code=409, detail="Event code already exists")
    event = Event(**data.model_dump())
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Event code already exists")
    db.refresh(event)
    return event

@app.put("/api/events/{event_id}", response_model=EventOut)
def update_event(event_id: int, data: EventUpdate, db: Session = Depends(get_db), admin: User = Depends(admin_user)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    changes = data.model_dump(exclude_unset=True)
    if "event_code" in changes and db.scalar(select(Event).where(Event.event_code == changes["event_code"], Event.id != event_id)):
        raise HTTPException(status_code=409, detail="Event code already exists")
    for key, value in changes.items(): setattr(event, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Event code already exists")
    db.refresh(event)
    return event

@app.delete("/api/events/{event_id}", status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), admin: User = Depends(admin_user)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    if db.scalar(select(Booking).where(Booking.event_id == event_id)):
        raise HTTPException(status_code=409, detail="Cannot delete an event with booking history")
    db.delete(event)
    db.commit()

@app.post("/api/events/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, data: AddSeatsInput, db: Session = Depends(get_db), admin: User = Depends(admin_user)):
    event = db.get(Event, event_id)
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    event.seats_available += data.seats
    db.commit()
    db.refresh(event)
    return event

@app.post("/api/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book_event(event_id: int, data: BookInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    event = db.scalar(select(Event).where(Event.id == event_id).with_for_update())
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    if utc(event.starts_at) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Past or started events cannot be booked")
    if data.tickets > event.seats_available:
        raise HTTPException(status_code=400, detail="Not enough seats available")
    event.seats_available -= data.tickets
    booking = Booking(user_id=user.id, event_id=event.id, tickets=data.tickets,
                      total_price=round(event.ticket_price * data.tickets, 2), status="confirmed")
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@app.get("/api/bookings/me", response_model=list[BookingOut])
def my_bookings(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(select(Booking).options(joinedload(Booking.event)).where(Booking.user_id == user.id)
                      .order_by(Booking.booked_at.desc())).unique().all()

@app.post("/api/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(booking_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    booking = db.scalar(select(Booking).options(joinedload(Booking.event)).where(Booking.id == booking_id))
    if not booking: raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user.id: raise HTTPException(status_code=403, detail="You can only cancel your own bookings")
    if booking.status == "cancelled": raise HTTPException(status_code=409, detail="Booking is already cancelled")
    if utc(booking.event.starts_at) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Cancellation is closed after the event starts")
    booking.status = "cancelled"
    booking.event.seats_available += booking.tickets
    db.commit()
    db.refresh(booking)
    return booking
