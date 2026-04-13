from pydantic import BaseModel
from typing import Optional

class NoteCreate(BaseModel):
    title: str
    content: Optional[str] = ""

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class NoteOut(BaseModel):
    id: int
    user_id: int
    title: str
    content: str

    model_config = {"from_attributes": True}