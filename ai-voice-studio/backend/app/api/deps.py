from functools import lru_cache

from app.core.config import get_settings
from app.jobs.audio_jobs import AudioJobManager
from app.services.content_generation_service import ContentGenerationService
from app.services.tts_generation_service import TTSGenerationService
from app.services.voice_manager import VoiceManager
from app.services.voice_validator import VoiceSystemValidator


@lru_cache
def get_voice_manager() -> VoiceManager:
    return VoiceManager()


def get_tts_generation_service() -> TTSGenerationService:
    return TTSGenerationService(get_voice_manager())


def get_content_generation_service() -> ContentGenerationService:
    return ContentGenerationService(get_settings())


@lru_cache
def get_voice_validator() -> VoiceSystemValidator:
    return VoiceSystemValidator()


@lru_cache
def get_audio_job_manager() -> AudioJobManager:
    settings = get_settings()
    return AudioJobManager(
        generation_service_factory=get_tts_generation_service,
        ttl_seconds=settings.audio_job_ttl_seconds,
    )
