from pydantic import BaseModel, Field


class ContentGenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=3, max_length=500)
    style: str = Field(default="auto", max_length=40)
    platform: str = Field(default="shorts", pattern="^(tiktok|reels|shorts)$")
    language: str = Field(default="es", max_length=12)


class ContentGenerateResponse(BaseModel):
    text: str
    provider: str
    style: str
    platform: str
