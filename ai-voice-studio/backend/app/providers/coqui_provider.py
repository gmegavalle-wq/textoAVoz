from pathlib import Path

from app.providers.base import TTSProvider
from app.services.voice_catalog import Voice

try:
    from TTS.api import TTS
except ImportError:
    TTS = None


class CoquiProvider(TTSProvider):
    provider_name = "coqui"

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: Voice,
        speed: float = 1.0,
        pitch: int = 0,
    ) -> None:
        if TTS is None:
            raise RuntimeError(
                "Coqui TTS no esta instalado. Active 'enable_coqui' y instale la dependencia si quiere usar este motor."
            )

        model_source = str(voice.model_path) if voice.model_path else voice.api_voice_name
        if not model_source:
            raise FileNotFoundError("No hay modelo Coqui disponible para esta voz.")

        coqui = TTS(model_name=model_source, progress_bar=False, gpu=False)
        coqui.tts_to_file(text=text, file_path=str(output_path))
