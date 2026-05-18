from pathlib import Path

from app.core.config import Settings
from app.providers.coqui_provider import CoquiProvider
from app.providers.edge_provider import EdgeTTSProvider
from app.providers.openai_provider import OpenAITTSProvider
from app.providers.piper_provider import PiperProvider
from app.providers.base import TTSProvider


def build_tts_providers(settings: Settings) -> dict[str, TTSProvider]:
    openai_provider = OpenAITTSProvider(settings)
    return {
        "edge": EdgeTTSProvider(),
        "piper": PiperProvider(Path(settings.piper_executable)),
        "coqui": CoquiProvider(),
        "openai": openai_provider,
        "online": openai_provider,
    }
