from pydantic import BaseModel, EmailStr, Field
from typing import Literal
from datetime import datetime

class ImageRequest(BaseModel):
    query: str
    provider: Literal["unsplash", "pexels", "all"] = "unsplash"
    per_page: int = Field(default=5, ge=1, le=30)


class ContentRequest(BaseModel):
    topic: str
    description: str
    model: Literal["openai", "gemini", "huggingface", "simple"] = "simple"
    count: int = Field(default=1, ge=1, le=10)  # 🔥 số lượng content

class EmailRequest(BaseModel):
    email: EmailStr
    subject: str
    content: str

class SchedulePostRequest(BaseModel):
    topic: str
    description: str
    model: Literal["openai", "gemini", "huggingface", "simple"] = "simple"
    scheduled_time: datetime = Field(..., description="Thời gian muốn đăng bài")
    count: int = Field(default=1, ge=1, le=10)

class FBPostRequest(BaseModel):
    page_id: str
    access_token: str
    topic: str
    description: str
    model: Literal["openai", "gemini", "huggingface", "simple"] = "simple"


class ScheduleFacebookPostRequest(BaseModel):
    message: str
    image_url: str | None = None
    scheduled_time: datetime = Field(..., description="Thời gian muốn đăng Facebook")