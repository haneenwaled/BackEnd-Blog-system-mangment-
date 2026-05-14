import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "Blog System"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "mysecretkey") #2 kan supersecretkey kan mo5tlaf ma3 haga tanya w kan lazem nwa7dhom
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # 1 أضفناها هنا

settings = Settings()