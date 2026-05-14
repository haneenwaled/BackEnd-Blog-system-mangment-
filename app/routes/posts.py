import time
from urllib import response

from fastapi import APIRouter, Depends, HTTPException, Response, status, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.post import Post
from app.schemas.post import PostCreate, PostUpdate, PostOut, PostListOut
from app.dependencies.auth import get_current_user
from app.models.users import User
from app.core.logger import app_logger
import traceback
import json
from app.core.redis_client import redis_client, check_redis 


router = APIRouter(prefix="/posts", tags=["Posts"])
#-----------------------------------for redis cahing--------------------------------------

def post_to_dict(post):
    return {
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "owner_id": post.owner_id,
        "owner": {
            "id": post.owner.id,
            "username": post.owner.username
        } if post.owner else None,
        "created_at": str(post.created_at),
        "updated_at": str(post.updated_at) if post.updated_at else None
    }

#POSTS-----------------------------------------------------------------

@router.put("/{post_id}", response_model=PostOut)
def update_post(
    post_id: int,
    post_data: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 🔥 DEBUG (بداية الفانكشن)
    app_logger.debug(f"UPDATE POST CALLED | post_id: {post_id} | user_id: {current_user.id}")

    post = db.query(Post).filter(Post.id == post_id).first()
        # permission check
    if current_user.role == "reader":
        app_logger.warning(f"UNAUTHORIZED UPDATE | user_id: {current_user.id}")

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Readers cannot update posts"
        )

    if current_user.role == "author" and post.owner_id != current_user.id:
        app_logger.warning(f"UNAUTHORIZED UPDATE | user_id: {current_user.id}")
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own posts"
        )
    if not post:
        app_logger.error(f"POST NOT FOUND | post_id: {post_id}")

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )


        
    # 🔥 DEBUG (قبل التعديل)
    app_logger.debug(f"OLD DATA | title: {post.title}")

    # ✅ مهم: update partial fields (مش overwrite)
    if post_data.title is not None:
        post.title = post_data.title

    if post_data.content is not None:
        post.content = post_data.content

    db.commit()
    db.refresh(post)
    # ✔ SUCCESS

    # 🗑️ cache invalidation
    redis_client.delete(f"post:{post_id}")
    clear_posts_cache()

    app_logger.info(f"POST UPDATED | post_id: {post_id} | by user_id: {current_user.id}")


    return post


#DELETE---------------------------------------------------------------------------------------------
@router.delete("/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 🔥 DEBUG
    app_logger.debug(f"DELETE POST CALLED | post_id: {post_id} | user_id: {current_user.id}")

    post = db.query(Post).filter(Post.id == post_id).first()
        # permission check
    if current_user.role == "reader":
        app_logger.warning(f"UNAUTHORIZED DELETE | user_id: {current_user.id}")

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Readers cannot delete posts"
        )
    if not post:
        app_logger.error(f"POST NOT FOUND FOR DELETE | post_id: {post_id}")

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )


    if current_user.role == "author" and post.owner_id != current_user.id:
        app_logger.warning(f"UNAUTHORIZED DELETE | user_id: {current_user.id}")

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own posts"
        )

    db.delete(post)
    db.commit()
    # 🗑️ cache invalidation
    redis_client.delete(f"post:{post_id}")
    clear_posts_cache()
    app_logger.warning(f"POST DELETED | post_id: {post_id} | by user_id: {current_user.id}")


    return {"message": "Post deleted successfully"}



######################################✅ CREATE POST - Author أو Admin بس
@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED)
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 🔥 DEBUG
    app_logger.debug(f"CREATE POST CALLED | user_id: {current_user.id}")

    # ❌ PERMISSION
    if current_user.role not in ["admin", "author"]:
        app_logger.warning(f"UNAUTHORIZED CREATE | user_id: {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only authors and admins can create posts"
        )

    try:
        new_post = Post(
            title=post_data.title,
            content=post_data.content,
            owner_id=current_user.id
        )

        db.add(new_post)
        db.commit()
        db.refresh(new_post)

        # ✔ SUCCESS
        clear_posts_cache()
        
        app_logger.info(f"POST CREATED | post_id: {new_post.id} | owner_id: {current_user.id}")

        return new_post

    except Exception as e:
        # ❌ ERROR
        app_logger.error(f"CREATE POST ERROR | {str(e)}")
        app_logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal Server Error")

#CREATE----------------------------------------------------------------------------


@router.get("/", response_model=PostListOut, status_code=status.HTTP_200_OK)
def get_all_posts(
    response: Response,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    start_time = time.time()  # ⏱️ start timer

    cache_key = f"posts:page:{page}:limit:{limit}"

    # ✅ CACHE CHECK
    cached = redis_client.get(cache_key)
    if cached:
        elapsed = round((time.time() - start_time) * 1000, 2)
        data = json.loads(cached)
        response.headers["X-Cache"] = "HIT"
        response.headers["X-Response-Time-ms"] = str(elapsed)
        app_logger.info(
                f"CACHE HIT | {cache_key} | items: {len(data['items'])} | {elapsed}ms"
            )        
        return data

    app_logger.info(f"CACHE MISS | {cache_key}")

    try:
        offset = (page - 1) * limit

        total = db.query(Post).count()
        posts = db.query(Post).order_by(Post.id).offset(offset).limit(limit).all()

        items = [post_to_dict(p) for p in posts]

        result = {
            "total": total,
            "page": page,
            "limit": limit,
            "items": items
        }

        # ✅ save cache
        redis_client.setex(cache_key, 60, json.dumps(result))

        elapsed = round((time.time() - start_time) * 1000, 2)
        response.headers["X-Cache"] = "MISS"
        response.headers["X-Response-Time-ms"] = str(elapsed)
        app_logger.info(f"DB RESPONSE | {cache_key} | {elapsed}ms")

        return result

    except Exception as e:
        app_logger.error(f"GET POSTS ERROR | {str(e)}")
        app_logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal Server Error")
    


#############################################################################3333

@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, response: Response, db: Session = Depends(get_db)):

    start_time = time.time()  # ⏱️ start timer

    cache_key = f"post:{post_id}"

    # ✅ check cache
    cached = redis_client.get(cache_key)
    if cached:
        elapsed = round((time.time() - start_time) * 1000, 2)

        app_logger.info(f"CACHE HIT | {cache_key} | {elapsed}ms")
        response.headers["X-Cache"] = "HIT"
        response.headers["X-Response-Time-ms"] = str(elapsed)
        return json.loads(cached)

    app_logger.info(f"CACHE MISS | {cache_key}")

    # ❌ DB
    post = db.query(Post).filter(Post.id == post_id).first()

    if not post:
        app_logger.error(f"POST NOT FOUND | post_id: {post_id}")
        raise HTTPException(status_code=404, detail="Post not found")

    result = post_to_dict(post)

    # ✅ save cache
    redis_client.setex(cache_key, 60, json.dumps(result))

    elapsed = round((time.time() - start_time) * 1000, 2)
    response.headers["X-Cache"] = "MISS"
    response.headers["X-Response-Time-ms"] = str(elapsed)
    app_logger.info(f"DB RESPONSE | {cache_key} | {elapsed}ms")

    return result

##########################################################################################


def clear_posts_cache():
    for key in redis_client.scan_iter("posts:*"):
        redis_client.delete(key)