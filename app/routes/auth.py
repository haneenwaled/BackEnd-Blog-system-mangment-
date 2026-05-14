from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.users import User
from app.schemas.user import UserCreate, UserLogin
from app.core.logger import auth_logger
from app.core.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):

    # 🔥 NEW: محاولة التسجيل
    auth_logger.info(f"REGISTER ATTEMPT | email: {user.email}")

    try:
        existing_user = db.query(User).filter(User.email == user.email).first()

        if existing_user:
            auth_logger.warning(f"REGISTER FAILED | email already exists: {user.email}")
            raise HTTPException(status_code=400, detail="Email already exists")

        new_user = User(
            username=user.username,
            email=user.email,
            password=hash_password(user.password),
            role="reader"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        auth_logger.info(f"REGISTER SUCCESS | user_id: {new_user.id}")
        auth_logger.info(f"USER CREATED | user_id: {new_user.id} | role: {new_user.role}")

        return {
            "message": "User created successfully",
            "role": new_user.role
        }

    # ✅ مهم جدًا
    except HTTPException as e:
        auth_logger.error(f"REGISTER ERROR | {e.status_code}: {e.detail}")
        raise e

    except Exception as e:
        auth_logger.error(f"REGISTER ERROR | {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Server Error")


# ---------------------- LOGIN ----------------------


@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):

    # ✅ log محاولة الـ login
    auth_logger.debug(f"LOGIN ATTEMPT | email: {user.email}")

    try:
        db_user = db.query(User).filter(User.email == user.email).first()

        if not db_user:
            auth_logger.warning(f"LOGIN FAILED | email not found: {user.email}")
            raise HTTPException(status_code=404, detail="User not found")

        if not verify_password(user.password, db_user.password):
            auth_logger.warning(f"LOGIN FAILED | wrong password: {user.email}")
            raise HTTPException(status_code=401, detail="Wrong password")

        token = create_access_token({
            "user_id": db_user.id,
            "role": db_user.role
        })

        auth_logger.info(f"LOGIN SUCCESS | user_id: {db_user.id} | role: {db_user.role}")
        auth_logger.debug(f"TOKEN GENERATED | user_id: {db_user.id}")

        return {
            "access_token": token,
            "role": db_user.role
        }

    # ✅ مهم جدًا
    except HTTPException as e:
        auth_logger.error(f"LOGIN ERROR | {e.status_code}: {e.detail}")
        raise e

    except Exception as e:
        auth_logger.error(f"LOGIN ERROR | {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Server Error")