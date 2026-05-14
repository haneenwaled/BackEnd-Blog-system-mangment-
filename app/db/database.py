from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import SQLAlchemyError
import logging

from app.core.logger import db_logger


DATABASE_URL = (
    "mssql+pyodbc://@localhost/fastapi_db"
    "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)
engine = create_engine(
    DATABASE_URL,
    echo=False,  # ❌ لغينا echo عشان نتحكم في logging بنفسنا
    pool_pre_ping=True
)

# 🔥 Logging لـ SQL (اختياري بس احترافي جدًا)
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

db_logger.info("DB ENGINE INITIALIZED")

# ---------------------- SESSION ----------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

# ---------------------- DEPENDENCY ----------------------
def get_db():
    db = SessionLocal()
    db_logger.debug("DB SESSION OPENED")

    try:
        yield db

        # ✔ لو كل حاجة تمام
        db_logger.debug("DB SESSION SUCCESS")

    except SQLAlchemyError as e:
        # ❌ DB ERROR
        db_logger.error(f"DB ERROR | {str(e)}")
        db.rollback()
        raise

    except Exception as e:
        # ❌ SYSTEM ERROR
        db_logger.critical(f"UNEXPECTED ERROR | {str(e)}")
        db.rollback()
        raise

    finally:

        db.close()
        db_logger.debug("DB SESSION CLOSED")



















#EL HETA DE KANET MAWGODA FL SESSION TALA3 ERROR EN KEDA DUPLICATE FA KHALA CODE SESSION W DATABASE KOLO FI HETA WAHDA
# 👇 حطي get_db هنا
#def get_db():
 #   db = SessionLocal()
  #  try:
   #     yield db
    #finally:
     #   db.close()