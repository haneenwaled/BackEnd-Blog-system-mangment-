from app.db.database import SessionLocal
from app.models.users import User
from app.core.security import hash_password
from app.models import *

db = SessionLocal()

users = [

    User(
        username="admin_user",
        email="admin@test.com",
        password=hash_password("122"),
        role="admin"
    ),

    User(
        username="normal_user",
        email="user@test.com",
        password=hash_password("123456"),
        role="reader"
    )
]

for user in users:

    existing = db.query(User).filter(User.email == user.email).first()

    if not existing:
        db.add(user)

db.commit()

print("Test users seeded successfully")