"""Run once to create the initial admin user in the database.

Usage:
    python -m scripts.seed_admin
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import *  # noqa
from app.models.user import User
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()
email = os.getenv("ADMIN_EMAIL", "admin@portal.local")
password = os.getenv("ADMIN_PASSWORD", "admin123")
name = os.getenv("ADMIN_NAME", "Admin")

existing = db.query(User).filter(User.email == email).first()
if existing:
    print(f"Admin already exists: {email}")
else:
    user = User(email=email, full_name=name, password_hash=hash_password(password), is_admin=True)
    db.add(user)
    db.commit()
    print(f"Admin created: {email} / {password}")
db.close()
