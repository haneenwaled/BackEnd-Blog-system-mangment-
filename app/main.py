from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.db.database import Base, engine
from app.models.users import User
from app.models.post import Post
from app.models.comment import Comment

from app.routes import auth, users, posts, comments, monitoring
from app.db.init_db import init_db

from starlette.middleware.base import BaseHTTPMiddleware
from app.middleware.logging_middleware import logging_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Blog Management System",
    lifespan=lifespan
)

#Base.metadata.create_all(bind=engine) #(MAWGODA IF INIT_DB )

#middleware
app.add_middleware(BaseHTTPMiddleware, dispatch=logging_middleware)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(BaseHTTPMiddleware, dispatch=logging_middleware)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(posts.router)
app.include_router(comments.router)
app.include_router(monitoring.router)


@app.get("/")
def root():
    return {"message": "Blog System is running 🚀"}