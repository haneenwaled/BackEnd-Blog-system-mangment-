from app.db.database import SessionLocal
from app.models.users import User
from app.core.security import hash_password

db = SessionLocal()

users = [
    User(username="admin1", email="admin@test.com", password=hash_password("123456"), role="admin"),
    User(username="author1", email="author@test.com", password=hash_password("123456"), role="author"),
    User(username="reader1", email="reader@test.com", password=hash_password("123456"), role="reader"),
]

db.add_all(users)
db.commit()
db.close()

print("Users inserted successfully")