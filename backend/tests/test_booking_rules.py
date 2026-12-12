from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, engine

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def register(email="user@example.com", role="user"):
    return client.post("/api/auth/register", json={
        "name": "Test User", "email": email, "password": "StrongPass123!"
    })


def login(email="user@example.com"):
    response = client.post("/api/auth/login", data={
        "username": email, "password": "StrongPass123!"
    })
    return response.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def create_event(token, **overrides):
    payload = {
        "event_code": "EVT-001", "name": "Test Concert", "venue": "Bengaluru Arena",
        "category": "concert",
        "starts_at": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
        "ticket_price": 500, "seats_available": 10
    }
    payload.update(overrides)
    return client.post("/api/events", json=payload, headers=auth(token))


def test_user_can_register_and_login():
    assert register().status_code == 201
    assert client.post("/api/auth/login", data={
        "username": "user@example.com", "password": "StrongPass123!"
    }).status_code == 200


def test_regular_user_cannot_create_event():
    register()
    token = login()
    assert create_event(token).status_code == 403


def test_admin_can_create_event_and_duplicate_code_is_rejected():
    from app.models import User
    from app.security import hash_password
    from app.database import SessionLocal
    db = SessionLocal()
    db.add(User(name="Admin", email="admin@example.com",
                password_hash=hash_password("StrongPass123!"), role="admin"))
    db.commit()
    db.close()
    token = login("admin@example.com")
    assert create_event(token).status_code == 201
    assert create_event(token, name="Duplicate").status_code == 409


def test_booking_reduces_seats_and_cancel_restores_them():
    register()
    token = login()
    admin = __import__("app.database", fromlist=["SessionLocal"]).SessionLocal()
    from app.models import User
    from app.security import hash_password
    admin.add(User(name="Admin", email="admin@example.com",
                   password_hash=hash_password("StrongPass123!"), role="admin"))
    admin.commit()
    admin.close()
    admin_token = login("admin@example.com")
    event = create_event(admin_token).json()
    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=auth(token))
    assert booking.status_code == 201
    assert booking.json()["total_price"] == 1000
    assert client.get("/api/events", headers=auth(token)).json()[0]["seats_available"] == 8
    cancelled = client.post(f"/api/bookings/{booking.json()['id']}/cancel", headers=auth(token))
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"
    assert client.get("/api/events", headers=auth(token)).json()[0]["seats_available"] == 10


def test_invalid_ticket_count_does_not_change_inventory():
    from app.database import SessionLocal
    from app.models import User
    from app.security import hash_password
    db = SessionLocal()
    db.add(User(name="Admin", email="admin@example.com",
                password_hash=hash_password("StrongPass123!"), role="admin"))
    db.commit()
    db.close()
    admin_token = login("admin@example.com")
    event = create_event(admin_token).json()
    register()
    token = login()
    response = client.post(f"/api/events/{event['id']}/book", json={"tickets": 11}, headers=auth(token))
    assert response.status_code == 400
    assert client.get("/api/events", headers=auth(token)).json()[0]["seats_available"] == 10

