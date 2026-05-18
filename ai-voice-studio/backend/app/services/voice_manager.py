import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

from app.core.config import get_settings
from app.services.audio_service import AudioService
from app.services.voice_catalog import Voice, get_voice, list_voices


class VoiceManager:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.audio_service = AudioService(
            output_dir=self.settings.outputs_dir,
            piper_executable=self.settings.piper_executable,
            ffmpeg_executable=self.settings.ffmpeg_executable,
        )
        self.active_voice_id = self._default_voice_id()

    def _default_voice_id(self) -> str:
        voices = [voice for voice in list_voices() if voice.provider == "piper" and voice.available]
        if voices:
            return voices[0].id
        return list_voices()[0].id

    def listar_voces_disponibles(self) -> list[Voice]:
        return list_voices()

    def cambiar_voz_en_tiempo_real(self, voice_id: str) -> Voice:
        voice = get_voice(voice_id)
        self.active_voice_id = voice.id
        return voice

    def descargar_o_cargar_modelos_de_voz(self, voice_id: str, allow_external: bool = False) -> Voice:
        voice = get_voice(voice_id)

        if voice.provider in {"openai", "online"}:
            if not allow_external:
                raise PermissionError(
                    "Se requiere permiso explícito para usar voces externas o descargar modelos remotos."
                )
            if not self.settings.tts_api_key:
                raise FileNotFoundError(
                    "No se ha configurado la clave API para el proveedor de voz externa."
                )
            return voice

        if voice.model_path and voice.model_path.exists() and voice.config_path and voice.config_path.exists():
            return voice

        if not allow_external or not voice.download_url:
            raise PermissionError(
                "No se puede cargar el modelo de voz local sin permiso o sin URL de descarga configurada."
            )

        model_path = voice.model_path
        config_path = voice.config_path
        if not model_path or not config_path:
            raise FileNotFoundError("No se pueden determinar las rutas de modelo/configuracion para esta voz.")

        self._download_file(voice.download_url, model_path)
        self._download_file(voice.download_url.replace(".onnx", ".onnx.json"), config_path)
        return voice

    def generar_audio_realista(
        self,
        texto: str,
        voz_seleccionada: Optional[str] = None,
        emocion: str = "neutral",
        formato: str = "mp3",
        speed: float = 1.0,
        pitch: int = 0,
        pause_style: str = "natural",
        allow_external: bool = False,
    ) -> tuple[str, Path, str]:
        voice_id = voz_seleccionada or self.active_voice_id
        voice = get_voice(voice_id)
        if voice.provider in {"openai", "online"} and not allow_external:
            raise PermissionError(
                "La voz seleccionada requiere permiso explícito para procesar audio en servicios externos."
            )

        return self.audio_service.create_voice(
            text=texto,
            voice_id=voice.id,
            audio_format=formato,
            speed=speed,
            pitch=pitch,
            pause_style=pause_style,
            emotion=emocion,
            allow_external=allow_external,
        )

    def _download_file(self, url: str, destination: Path) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(url, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                destination.write_bytes(response.read())
        except urllib.error.HTTPError as error:
            raise RuntimeError(
                f"No se pudo descargar el modelo de voz: {error.code} {error.reason}"
            ) from error
        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Fallo de conexion al descargar el modelo de voz: {error.reason}"
            ) from error
