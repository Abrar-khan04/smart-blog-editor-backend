from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any

class PostBase(BaseModel):
    title: str
    content: Dict[str, Any] = Field(..., description="Lexical Editor JSON State")
    status: str= "draft" 

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[Dict[str, Any]] = None
    status: Optional[str] = None

class Post(PostBase):
    id: str
    created_at: datetime
    updated_at: datetime 

    class Config:
        from_attributes = True