from pydantic import BaseModel, ConfigDict
from typing import Optional

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    source: str | None = None   # 👈 مهم

    model_config = ConfigDict(from_attributes=True)

class RoleUpdate(BaseModel):
    role: str  # "admin", "author", "reader"