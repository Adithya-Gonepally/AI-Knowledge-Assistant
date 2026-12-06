from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal

class ConversationCreate(BaseModel):
    title: str


class ConversationResponse(BaseModel):
    id: int
    title: str
    created_at: datetime

    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    role: Literal["user"]
    content: str


class ConversationAskRequest(BaseModel):
    content: str = Field(min_length=3, max_length=1000)


class ConversationUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=255)