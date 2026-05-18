import logging
from typing import Callable
from uuid import uuid4

from app.schemas.tts import TTSRequest, TTSResponse
from app.services.tts_generation_service import TTSGenerationService
from app.jobs.stores import InMemoryAudioJobStore

logger = logging.getLogger(__name__)


class AudioJobManager:
    def __init__(
        self,
        generation_service_factory: Callable[[], TTSGenerationService],
        ttl_seconds: int = 3600,
        store: InMemoryAudioJobStore | None = None,
    ) -> None:
        self._generation_service_factory = generation_service_factory
        self._store = store or InMemoryAudioJobStore(ttl_seconds=ttl_seconds)

    def create_job(self) -> str:
        job_id = uuid4().hex
        self._set_job(job_id, {"status": "queued", "result": None, "error": None})
        return job_id

    def get_job(self, job_id: str) -> dict | None:
        return self._store.get(job_id)

    def generate_speech(self, job_id: str, payload: TTSRequest) -> None:
        self._set_job(job_id, {"status": "running", "result": None, "error": None})

        try:
            generation_service = self._generation_service_factory()
            generated_audio = generation_service.generate(payload)
            result = generated_audio.to_response(
                audio_url=f"/outputs/{generated_audio.filename}"
            )
            self._set_job(
                job_id,
                {"status": "completed", "result": result.model_dump(), "error": None},
            )
        except Exception as error:
            logger.exception("Audio generation job failed")
            self._set_job(
                job_id,
                {"status": "failed", "result": None, "error": str(error)},
            )

    def _set_job(self, job_id: str, data: dict) -> None:
        self._store.set(job_id, data)
