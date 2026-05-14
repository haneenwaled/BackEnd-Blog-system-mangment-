from pydantic import BaseModel

class CommentCreate(BaseModel):
    content: str
    parent_comment_id: int | None = None


from pydantic import BaseModel

class CommentResponse(BaseModel):
    id: int
    content: str
    user_id: int
    replies: list["CommentResponse"] = []

    model_config = {"from_attributes": True}  # ✅ بدل class Config

CommentResponse.model_rebuild()  # ✅ مهم عشان الـ recursive type يشتغل