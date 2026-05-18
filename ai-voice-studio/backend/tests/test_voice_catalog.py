import unittest

from app.services.voice_catalog import get_voice, list_voices


class VoiceCatalogTest(unittest.TestCase):
    def test_edge_creator_voices_are_branded(self) -> None:
        voices = list_voices()
        voice_names = {voice.name for voice in voices}

        self.assertIn("Voz storyteller", voice_names)
        self.assertIn("Voz narrativa TikTok", voice_names)

    def test_default_edge_voice_exists(self) -> None:
        voice = get_voice("edge-storyteller")

        self.assertEqual(voice.provider, "edge")
        self.assertEqual(voice.api_voice_name, "es-MX-DaliaNeural")
