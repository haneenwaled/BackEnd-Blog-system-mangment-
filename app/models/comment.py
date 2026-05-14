from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    content = Column(String, nullable=False)

    post_id = Column(Integer, ForeignKey("posts.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    parent_comment_id = Column(Integer, ForeignKey("comments.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("Post", back_populates="comments")
    user = relationship("User")

    # ✅ الحل: remote_side بيقول لـ SQLAlchemy إن id هو الـ "one" side
    replies = relationship(
        "Comment",
        backref="parent",
        foreign_keys=[parent_comment_id],
        remote_side=[id]  # 👈 دي اللي كانت ناقصة
    )