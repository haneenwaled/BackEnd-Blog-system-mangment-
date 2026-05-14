from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from app.core.config import settings

security = HTTPBearer()

class TokenData:
    def __init__(self, user_id: int, role: str):
        self.user_id = user_id
        self.id = user_id  # ✅ alias عشان الكود القديم يشتغل
        self.role = role

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return TokenData(
            user_id=payload["user_id"],
            role=payload["role"]
        )

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")