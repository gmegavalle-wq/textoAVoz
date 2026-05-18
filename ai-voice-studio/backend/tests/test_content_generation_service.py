import unittest

from app.core.config import get_settings
from app.schemas.content import ContentGenerateRequest
from app.services.content_generation_service import ContentGenerationService


class ContentGenerationServiceTest(unittest.TestCase):
    def test_local_generation_returns_editable_script(self) -> None:
        settings = get_settings()
        settings.gemini_api_key = None
        service = ContentGenerationService(settings)
        payload = ContentGenerateRequest(
            prompt="tecnologia para creadores",
            style="hook",
            platform="shorts",
        )

        result = service.generate(payload)

        self.assertEqual(result.provider, "local-template")
        self.assertIn("tecnologia para creadores", result.text)
        self.assertLessEqual(len(result.text), settings.ai_max_output_chars)

    def test_local_generation_infers_terror_style(self) -> None:
        settings = get_settings()
        settings.gemini_api_key = None
        service = ContentGenerationService(settings)
        payload = ContentGenerateRequest(
            prompt="Hazme una historia de terror corta",
            style="auto",
            platform="tiktok",
        )

        result = service.generate(payload)

        self.assertIn("Todo empezó", result.text)
