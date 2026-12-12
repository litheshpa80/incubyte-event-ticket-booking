# Backend

FastAPI REST API with SQLAlchemy persistence, JWT authentication, role-based admin endpoints, and booking inventory rules.

## Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

## Admin account
For local development, register a normal account and promote it using the one-time script:
```powershell
python create_admin.py admin@example.com
```
