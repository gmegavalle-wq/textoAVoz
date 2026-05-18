import unittest
from pathlib import Path

from app.schemas.tts import TTSRequest
from app.services.tts_generation_service import TTSGenerationService


class FakeVoiceManager:
    def generar_audio_realista(
        self,
        texto,
        voz_seleccionada=None,
        emocion="neutral",
        formato="mp3",
        speed=1.0,
        pitch=0,
        pause_style="natural",
        allow_external=False,
    ):
        return "audio-1", Path("storage/outputs/audio-1.mp3"), "fake-engine"


class TTSGenerationServiceTest(unittest.TestCase):
    def test_generate_returns_domain_result(self) -> None:
        service = TTSGenerationService(FakeVoiceManager())
        payload = TTSRequest(text="Hola mundo", voice="fake", format="mp3")

        generated = service.generate(payload)

        self.assertEqual(generated.id, "audio-1")
        self.assertEqual(generated.filename, "audio-1.mp3")
        self.assertEqual(generated.format, "mp3")
        self.assertEqual(generated.engine, "fake-engine")
        self.assertEqual(generated.voice, "fake")
