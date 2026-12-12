import sys
from app.database import SessionLocal
from app.models import User

if len(sys.argv) != 2:
    raise SystemExit("Usage: python create_admin.py email@example.com")
db = SessionLocal()
user = db.query(User).filter(User.email == sys.argv[1]).first()
if not user:
    raise SystemExit("User not found; register first.")
user.role = "admin"
db.commit()
print(f"{user.email} is now an admin.")
db.close()
