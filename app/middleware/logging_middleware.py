import logging
import time
from fastapi import Request
from app.core.logger import app_logger


async def logging_middleware(request: Request, call_next):
    start_time = time.time()

    # 🔥 1. DEBUG (تفاصيل request)
    app_logger.debug(f"HEADERS | {request.headers}")

    # 🔥 2. INFO (request أساسي)
    app_logger.info(f"REQUEST | {request.method} {request.url.path}")

    try:
        response = await call_next(request)

        duration = round((time.time() - start_time) * 1000, 2)

        # 🔥 3. تحديد level حسب status
        if response.status_code >= 500:
            level = logging.ERROR
        elif response.status_code >= 400:
            level = logging.WARNING
        else:
            level = logging.INFO

        # 🔥 4. response log
        app_logger.log(
            level,
            f"RESPONSE | {request.method} {request.url.path} | {response.status_code} | {duration}ms"
        )

        return response

    except Exception as e:
        duration = round((time.time() - start_time) * 1000, 2)

        # 🔥 5. ERROR
        app_logger.error(
            f"ERROR | {request.method} {request.url.path} | {duration}ms | {str(e)}"
        )

        # 🔥 6. CRITICAL (لو حصل crash فعلي)
        app_logger.critical(
            f"CRITICAL | system crash on {request.method} {request.url.path}"
        )

        raise