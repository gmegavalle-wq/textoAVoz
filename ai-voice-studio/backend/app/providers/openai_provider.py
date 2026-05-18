import json
import urllib.error
import urllib.request
from pathlib import Path

from app.core.config import Settings
from app.providers.base import TTSProvider
from app.services.voice_catalog import Voice


class OpenAITTSProvider(TTSProvider):
    provider_name = "openai"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: Voice,
        speed: float = 1.0,
        pitch: int = 0,
    ) -> None:
        if not self.settings.allow_external_voices:
            raise PermissionError("Permiso de voces externas no habilitado en configuracion.")

        if not self.settings.tts_api_key:
            raise FileNotFoundError(
                "No se ha configurado la clave API para el proveedor de voz externa."
            )

        if self.settings.tts_api_provider != "openai":
            raise ValueError(
                f"Proveedor online no soportado: {self.settings.tts_api_provider}"
            )

        url = "https://api.openai.com/v1/audio/speech"
        payload = {
            "model": self.settings.online_tts_model,
            "voice": voice.api_voice_name or voice.id,
            "input": text,
            "format": "mp3",
        }
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.settings.tts_api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                output_path.write_bytes(response.read())
        except urllib.error.HTTPError as error:
            payload = error.read().decode("utf-8", errors="ignore")
            raise RuntimeError(
                f"Fallo al generar audio externo: {error.code} {payload}"
            ) from error
        except urllib.error.URLError as error:
            raise RuntimeError(
                f"No se pudo conectar con el proveedor de voz externa: {error.reason}"
            ) from error
