from fastapi import APIRouter

from app.api.v1.content import router as content_router
from app.api.v1.tts import router as tts_router

api_router = APIRouter()
api_router.include_router(content_router)
api_router.include_router(tts_router)
