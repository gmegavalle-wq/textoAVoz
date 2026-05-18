from pydantic import BaseModel, Field
from typing import Literal


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    voice: str = Field(default="edge-storyteller")
    language: str = Field(default="es")
    format: str = Field(default="mp3", pattern="^(wav|mp3)$")
    speed: float = Field(default=1.0, ge=0.7, le=1.3)
    pitch: int = Field(default=0, ge=-20, le=20)
    pause_style: str = Field(default="natural", pattern="^(none|natural|dramatic)$")
    emotion: str = Field(default="neutral", pattern="^(neutral|happy|serious)$")
    allow_external: bool = Field(default=False)


class RealisticTTSRequest(TTSRequest):
    pass


class LoadVoiceRequest(BaseModel):
    voice: str = Field(...)
    allow_external: bool = Field(default=False)


class SetVoiceRequest(BaseModel):
    voice: str = Field(...)


class TTSResponse(BaseModel):
    id: str
    text_preview: str
    audio_url: str
    format: str
    engine: str
    voice: str


class VoiceResponse(BaseModel):
    id: str
    name: str
    locale: str
    quality: str
    provider: str
    available: bool
    supported_emotions: list[str]


class TTSJobCreateResponse(BaseModel):
    job_id: str
    status: Literal["queued"]
    status_url: str


class TTSJobStatusResponse(BaseModel):
    job_id: str
    status: Literal["queued", "running", "completed", "failed"]
    result: TTSResponse | None = None
    error: str | None = None
