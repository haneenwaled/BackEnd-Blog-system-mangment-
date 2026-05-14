import json
import time

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.users import User
from app.schemas.user import UserOut, RoleUpdate
from app.dependencies.auth import get_current_user
from typing import List
from app.core.logger import app_logger
from app.core.redis_client import redis_client
router = APIRouter(prefix="/users", tags=["Users"])

VALID_ROLES = ["admin", "author", "reader"]
CACHE_TTL = 60  # seconds

def user_to_dict(user):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role
    }
# ---------------------- GET ALL USERS ----------------------
@router.get("/", status_code=status.HTTP_200_OK)
def get_all_users(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    start_time = time.time()

    app_logger.debug(f"GET ALL USERS CALLED | user_id: {current_user.id}")

    if current_user.role != "admin":
        app_logger.warning(f"UNAUTHORIZED ACCESS USERS LIST | user_id: {current_user.id}")
        raise HTTPException(status_code=403, detail="Admin access required")

    cache_key = "users:all"

    # ================= CACHE CHECK =================
    cached = redis_client.get(cache_key)
    if cached:
        elapsed = round((time.time() - start_time) * 1000, 2)

        data = json.loads(cached)

        app_logger.info(f"CACHE HIT | {cache_key} | {elapsed}ms | source: cache")

        return {
            "source": "CACHE (Redis) ⚡",
            "response_time_ms": elapsed,
            "cache_key": cache_key,
            "count": len(data),
            "data": data
        }

    # ================= DB HIT =================
    app_logger.info(f"CACHE MISS | {cache_key}")

    users = db.query(User).all()

    result = [user_to_dict(u) for u in users]

    redis_client.setex(cache_key, CACHE_TTL, json.dumps(result))

    elapsed = round((time.time() - start_time) * 1000, 2)

    app_logger.info(f"DB RESPONSE | {cache_key} | {elapsed}ms | count: {len(result)} | source: db")

    return {
        "source": "DATABASE 🐌 (saved to cache)",
        "response_time_ms": elapsed,
        "cache_key": cache_key,
        "ttl_seconds": CACHE_TTL,
        "count": len(result),
        "data": result
    }



#---------------------- GET USER BY ID ----------------------
from fastapi import Response
@router.get("/{user_id}", response_model=dict, status_code=status.HTTP_200_OK)
def get_user(
    user_id: int,
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    start_time = time.time()

    app_logger.debug(
        f"GET USER CALLED | target_user_id: {user_id} | by admin: {current_user.id}"
    )

    if current_user.role != "admin":
        app_logger.warning(f"UNAUTHORIZED GET USER | user_id: {current_user.id}")
        raise HTTPException(status_code=403, detail="Admin access required")

    cache_key = f"user:{user_id}"

    # ================= CACHE CHECK =================
    cached = redis_client.get(cache_key)
    if cached:
        elapsed = round((time.time() - start_time) * 1000, 2)

        data = json.loads(cached)

        app_logger.info(f"CACHE HIT | {cache_key} | {elapsed}ms | source: cache")

        response.headers["X-Cache"] = "HIT"
        response.headers["X-Response-Time-ms"] = str(elapsed)

        return {
            "source": "CACHE (Redis) ⚡",
            "response_time_ms": elapsed,
            "cache_key": cache_key,
            "data": data
        }

    # ================= DB HIT =================
    app_logger.info(f"CACHE MISS | {cache_key}")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        app_logger.error(f"USER NOT FOUND | user_id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")

    result = user_to_dict(user)

    redis_client.setex(cache_key, CACHE_TTL, json.dumps(result))

    elapsed = round((time.time() - start_time) * 1000, 2)

    response.headers["X-Cache"] = "MISS"
    response.headers["X-Response-Time-ms"] = str(elapsed)

    app_logger.info(f"DB RESPONSE | {cache_key} | {elapsed}ms | source: db")

    return {
        "source": "DATABASE 🐌 (saved to cache)",
        "response_time_ms": elapsed,
        "cache_key": cache_key,
        "ttl_seconds": CACHE_TTL,
        "data": result
    }







# ---------------------- UPDATE ROLE ----------------------
@router.put("/{user_id}/role", response_model=UserOut)
def update_user_role(
    user_id: int,
    role_data: RoleUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # 🔥 DEBUG
    app_logger.debug(f"UPDATE ROLE CALLED | target_user_id: {user_id} | new_role: {role_data.role}")

    if current_user.role != "admin":
        app_logger.warning(f"UNAUTHORIZED ROLE UPDATE | user_id: {current_user.id}")
        raise HTTPException(status_code=403, detail="Admin access required")

    if role_data.role not in VALID_ROLES:
        app_logger.warning(f"INVALID ROLE ATTEMPT | role: {role_data.role}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid role. Must be one of: {VALID_ROLES}"
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        app_logger.error(f"USER NOT FOUND FOR ROLE UPDATE | user_id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")

    old_role = user.role
    user.role = role_data.role
    db.commit()
    db.refresh(user)

    clear_users_cache()
    # ✔ INFO
    app_logger.info(f"ROLE UPDATED | user_id: {user_id} | {old_role} -> {role_data.role}")
  
    return user_to_dict(user)





# ---------------------- DELETE USER ----------------------
@router.delete("/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # 🔥 DEBUG
    app_logger.debug(f"DELETE USER CALLED | target_user_id: {user_id} | by admin: {current_user.id}")

    if current_user.role != "admin":
        app_logger.warning(f"UNAUTHORIZED DELETE USER | user_id: {current_user.id}")
        raise HTTPException(status_code=403, detail="Admin access required")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        app_logger.error(f"USER NOT FOUND FOR DELETE | user_id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    clear_users_cache()
    # ✔ WARNING (delete)
    app_logger.warning(f"USER DELETED | user_id: {user_id} | username: {user.username}")

    return {"message": f"User {user.username} deleted successfully"}


#########################################################################

def clear_users_cache():
    for key in redis_client.scan_iter(match="users:*"):
        redis_client.delete(key)        