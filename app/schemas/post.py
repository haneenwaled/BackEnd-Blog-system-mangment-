
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

#✅ للـ CREATE - اللي بييجي من الـ request
class PostCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    content: str = Field(..., min_length=10)

#✅ للـ UPDATE - كل حاجة Optional
class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    content: Optional[str] = Field(None, min_length=10)

#✅ الـ owner اللي بيظهر جوا الـ post response
class OwnerOut(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True

#✅ للـ RESPONSE - اللي بيرجع للـ client
class PostOut(BaseModel):
    id: int
    title: str
    content: str
    owner_id: int
    owner: OwnerOut
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # عشان يقرأ من SQLAlchemy object

#✅ للـ pagination
class PostListOut(BaseModel):
    total: int
    page: int
    limit: int
    items: list[PostOut]