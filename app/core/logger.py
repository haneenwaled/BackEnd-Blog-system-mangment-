import logging
import os
from logging.handlers import RotatingFileHandler

# إنشاء فولدر logs لو مش موجود
os.makedirs("logs", exist_ok=True)


def setup_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False  # منع التكرار

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )



    # ✅ 1. كل الـ logs
    file_handler = RotatingFileHandler(
        "logs/app.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)



    # ✅ 2. Errors فقط
    error_handler = RotatingFileHandler(
        "logs/error.log",
        maxBytes=2 * 1024 * 1024,
        backupCount=3
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)

    # ✅ 3. Critical logs (اختياري بس جامد)
    critical_handler = RotatingFileHandler(
        "logs/critical.log",
        maxBytes=1 * 1024 * 1024,
        backupCount=2
    )
    critical_handler.setLevel(logging.CRITICAL)
    critical_handler.setFormatter(formatter)

    # ✅ 4. Console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # منع تكرار handlers
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(error_handler)
        logger.addHandler(critical_handler)
        logger.addHandler(console_handler)

    return logger


# ✅ Loggers
app_logger = setup_logger("app")
auth_logger = setup_logger("auth")
db_logger = setup_logger("db")
