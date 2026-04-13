from pydantic import BaseModel
from typing import Optional

class TaskCreate(BaseModel):
    title: str
    status: Optional[str] = "todo"

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None

class TaskOut(BaseModel):
    id: int
    user_id: int
    title: str
    status: str

    model_config = {"from_attributes": True}