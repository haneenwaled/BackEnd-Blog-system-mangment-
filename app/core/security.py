from datetime import datetime, timedelta ,timezone
from jose import jwt
from passlib.context import CryptContext
from app.core.config import settings  # 3 استخدم settings بدل hardcoded values


# ======================
# PASSWORD HASHING (Argon2)
# ======================
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


# ======================
# HASH PASSWORD
# ======================
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


# ======================
# VERIFY PASSWORD (SAFE)
# ======================
def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        if not hashed_password:
            return False
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        print("PASSWORD VERIFY ERROR:", e)
        return False


# ======================
# CREATE JWT TOKEN
# ======================


def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    })

    token = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return token


""""def create_access_token(data: dict):
    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)  # ✅
    to_encode.update({"exp": expire})

    token = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)  # ✅

    return token

"""


#DA EL ETGHIR HATENA DA BADL DA
#hardcoded values          settings centralized
#bcrypt_sha256             argon2
#inconsistent system       unified security system
#ممكن يعمل Invalid token    stable JWT