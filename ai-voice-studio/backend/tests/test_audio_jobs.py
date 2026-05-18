import unittest
from pathlib import Path

from app.domain.audio import GeneratedAudio
from app.jobs.audio_jobs import AudioJobManager


class FakeGenerationService:
    def generate(self, payload):
        return GeneratedAudio(
            id="audio-1",
            text_preview=payload.text[:120],
            path=Path("storage/outputs/audio-1.mp3"),
            engine="test",
            voice=payload.voice,
        )


class AudioJobManagerTest(unittest.TestCase):
    def test_create_job_starts_queued(self) -> None:
        manager = AudioJobManager(lambda: FakeGenerationService(), ttl_seconds=60)

        job_id = manager.create_job()
        job = manager.get_job(job_id)

        self.assertIsNotNone(job)
        self.assertEqual(job["job_id"], job_id)
        self.assertEqual(job["status"], "queued")
        self.assertIsNone(job["result"])
        self.assertIsNone(job["error"])

    def test_unknown_job_returns_none(self) -> None:
        manager = AudioJobManager(lambda: FakeGenerationService(), ttl_seconds=60)

        self.assertIsNone(manager.get_job("missing"))

    def test_generate_speech_completes_job(self) -> None:
        from app.schemas.tts import TTSRequest

        manager = AudioJobManager(lambda: FakeGenerationService(), ttl_seconds=60)
        job_id = manager.create_job()
        payload = TTSRequest(text="Hola", voice="test", format="mp3")

        manager.generate_speech(job_id, payload)
        job = manager.get_job(job_id)

        self.assertEqual(job["status"], "completed")
        self.assertEqual(job["result"]["audio_url"], "/outputs/audio-1.mp3")
