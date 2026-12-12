# Evently — Event Ticket Booking System

A full-stack event ticket booking SPA built for the Incubyte TDD Kata.

## Stack
- Backend: Python 3.12, FastAPI, SQLAlchemy 2, JWT, Argon2 password hashing
- Database: persistent SQLite by default; PostgreSQL supported through DATABASE_URL
- Frontend: React, Vite, Tailwind CSS, Lucide icons
- Tests: pytest + FastAPI TestClient

## Features
- Registration and JWT login; passwords are hashed with Argon2.
- Admin-only event create, update, delete and add-seats endpoints.
- Upcoming events and filters for name, venue, category, date range and price range.
- Booking validates whole-number ticket quantities, event start time and available inventory.
- Booking snapshots ticket price and timestamp; cancellation marks the booking and restores seats.
- Users can view and cancel only their own bookings before the event starts.
- Event codes are unique at application and database levels.

## Run locally (Windows PowerShell)
### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

Register an account, then promote it to admin for local assessment/demo use:
```powershell
python create_admin.py your-email@example.com
```

### Frontend
In a second terminal:
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Tests
```powershell
cd backend
pytest -v --junitxml=test-report.xml
```

## Environment
- JWT_SECRET_KEY: set a long random secret before deployment.
- DATABASE_URL: optional SQLAlchemy URL; defaults to a persistent SQLite file.

## My AI Usage
ChatGPT was used as an AI pair-programming assistant to help break down the supplied requirements, draft an initial test suite and application scaffold, review validation and authorization rules, troubleshoot test/build failures, and improve documentation. I reviewed and ran the implementation and am responsible for understanding and explaining it. AI assistance must be disclosed accurately.

The assessment asks for complete, unedited AI chat exports for every session to be included in `prompts/`. The ChatGPT data export was requested on 12 December 2026, and OpenAI has confirmed that preparation has started; the download email has not arrived yet. **The original exports are therefore not included in this package yet.** Add them to `prompts/` before submission if they arrive. Do not treat the README or this status note as a substitute for the original conversations.

## Git co-authorship
For AI-assisted commits, include a short explanation and a `Co-authored-by` trailer naming the AI assistant.

## Known limitations
- The admin promotion script is for local assessment use only; production requires controlled admin provisioning.
- SQLite is suitable for local evaluation. Use PostgreSQL and add concurrent booking integration tests before production.
- Add deployment secrets, HTTPS, rate limiting, structured logging and stronger concurrency controls before production use.

## Screenshots

### Login / registration
![Evently login screen](screenshots/login-screen.png)

### Events dashboard
![Events dashboard](screenshots/events-dashboard.png)

### Booking flow
![Booking flow](screenshots/booking-flow.png)

### Admin event-management panel
![Admin event-management panel](screenshots/admin-panel.png)

A separate My Bookings screenshot is not included because the current capture is byte-for-byte identical to the admin-panel screenshot. The four screenshots above are the distinct images currently present.

## Local demo account
- Email: evently.demo@example.com
- Password: EventlyDemo!2026
- Role: admin

This account and the sample Bengaluru Music & Arts Festival event are local demonstration data only. Change or remove the demo credentials before any public deployment.
