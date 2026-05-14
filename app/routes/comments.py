import traceback
import time
import json
from urllib import response
from app.models.post import Post
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.comment import Comment
from app.schemas.comment import CommentCreate, CommentResponse
from app.dependencies.auth import get_current_user
from app.utils.comment_tree import build_comment_tree
from app.core.logger import app_logger
from app.core.redis_client import redis_client

router = APIRouter(prefix="/comments", tags=["Comments"])


   
# ---------------------- GET COMMENTS ----------------------


@router.get("/posts/{post_id}", response_model=list[CommentResponse])
def get_comments_tree(post_id: int, response: Response,db: Session = Depends(get_db)):

    start_time = time.time()

    cache_key = f"comments:post:{post_id}"

    # =====================
    # ✅ CACHE CHECK
    # =====================
    cached = redis_client.get(cache_key)
    if cached:
        elapsed = round((time.time() - start_time) * 1000, 2)

        app_logger.info(f"CACHE HIT | {cache_key} | {elapsed}ms")
        response.headers["X-Cache"] = "HIT"
        response.headers["X-Response-Time-ms"] = str(elapsed)
        return json.loads(cached)

    app_logger.info(f"CACHE MISS | {cache_key}")

    try:
        comments = db.query(Comment).filter(Comment.post_id == post_id).all()

        result = build_comment_tree(comments)

        # =====================
        # ✅ SAVE TO REDIS
        # =====================
        redis_client.setex(cache_key, 60, json.dumps(result))

        elapsed = round((time.time() - start_time) * 1000, 2)
        response.headers["X-Cache"] = "MISS"
        response.headers["X-Response-Time-ms"] = str(elapsed)
        app_logger.info(f"DB RESPONSE | {cache_key} | {elapsed}ms")

        return result

    except Exception as e:
        app_logger.error(f"GET COMMENTS ERROR | {str(e)}")
        app_logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal Server Error")
    


# ---------------------- ADD COMMENT ----------------------
from app.models.post import Post

# ---------------------- ADD COMMENT ----------------------
@router.post("/posts/{post_id}/comments")
def add_comment(
    post_id: int,
    data: CommentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # 🔥 DEBUG
    app_logger.debug(f"ADD COMMENT CALLED | post_id: {post_id} | user_id: {current_user.id}")

    try:

        # ✅ CHECK IF POST EXISTS
        post = db.query(Post).filter(Post.id == post_id).first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        # ✅ CREATE COMMENT
        comment = Comment(
            content=data.content,
            post_id=post_id,
            user_id=current_user.id,
            parent_comment_id=data.parent_comment_id
        )

        db.add(comment)
        db.commit()
        db.refresh(comment)

        clear_comments_cache(post_id)
        clear_all_comments_cache()

        # ✔ SUCCESS
        app_logger.info(
            f"COMMENT ADDED | comment_id: {comment.id} | post_id: {post_id} | user_id: {current_user.id}"
        )

        return comment
    
    except HTTPException:
        raise
    except Exception as e:
        # ❌ ERROR
        app_logger.error(f"ADD COMMENT ERROR | {str(e)}")
        app_logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal Server Error")





# ---------------------- DELETE COMMENT ----------------------

@router.delete("/{comment_id}")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # 🔥 DEBUG
    app_logger.debug(f"DELETE COMMENT CALLED | comment_id: {comment_id} | user_id: {current_user.id}")

    comment = db.query(Comment).filter(Comment.id == comment_id).first()

    # ❌ NOT FOUND
    if not comment:
        app_logger.error(f"COMMENT NOT FOUND | comment_id: {comment_id}")
        raise HTTPException(status_code=404, detail="Comment not found")

    # ❌ PERMISSION
    if comment.user_id != current_user.id and current_user.role != "admin":
        app_logger.warning(f"UNAUTHORIZED DELETE COMMENT | user_id: {current_user.id} | comment_id: {comment_id}")
        raise HTTPException(status_code=403, detail="Not allowed")

    db.delete(comment)
    db.commit()

    clear_comments_cache(comment.post_id)
    clear_all_comments_cache()
    # ✔ DELETE
    app_logger.warning(f"COMMENT DELETED | comment_id: {comment_id} | by user_id: {current_user.id}")

    return {"message": "Deleted"}




@router.put("/{comment_id}")
def update_comment(
    comment_id: int,
    data: CommentCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    app_logger.debug(f"UPDATE COMMENT CALLED | comment_id: {comment_id} | user_id: {current_user.id}")

    try:
        comment = db.query(Comment).filter(Comment.id == comment_id).first()

        if not comment:
            app_logger.error(f"COMMENT NOT FOUND | comment_id: {comment_id}")
            raise HTTPException(status_code=404, detail="Comment not found")

        # permission check
        if comment.user_id != current_user.id and current_user.role != "admin":
            app_logger.warning(
                f"UNAUTHORIZED UPDATE COMMENT | user_id: {current_user.id} | comment_id: {comment_id}"
            )
            raise HTTPException(status_code=403, detail="Not allowed")

        # update fields
        if data.content is not None:
            comment.content = data.content

        if data.parent_comment_id is not None:
            comment.parent_comment_id = data.parent_comment_id

        db.commit()
        db.refresh(comment)

        # 🔥 CACHE INVALIDATION (important)
        clear_comments_cache(comment.post_id)
        clear_all_comments_cache()

        app_logger.info(
            f"COMMENT UPDATED | comment_id: {comment_id} | post_id: {comment.post_id}"
        )

        return comment

    except Exception as e:
        app_logger.error(f"UPDATE COMMENT ERROR | {str(e)}")
        app_logger.debug(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal Server Error")


########################################################################33333
def clear_all_comments_cache():
    for key in redis_client.scan_iter(match="comments:*"):
        redis_client.delete(key)
   

def clear_comments_cache(post_id: int):
    redis_client.delete(f"comments:post:{post_id}")    