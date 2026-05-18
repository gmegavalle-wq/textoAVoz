from pathlib import Path
from typing import Optional
from uuid import uuid4

from app.core.config import get_settings
from app.infrastructure.ffmpeg import FfmpegService
from app.providers.registry import build_tts_providers
from app.services.voice_catalog import Voice, get_voice
from app.services.voice_validator import VoiceSystemValidator


class AudioService:
    def __init__(
        self,
        output_dir: Path,
        piper_executable: Path,
        ffmpeg_executable: str = "ffmpeg",
    ) -> None:
        self.output_dir = output_dir
        self.piper_executable = piper_executable
        self.ffmpeg_executable = ffmpeg_executable
        self.settings = get_settings()
        self.validator = VoiceSystemValidator()
        self.ffmpeg = FfmpegService(ffmpeg_executable)
        self.providers = build_tts_providers(self.settings)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_voice(
        self,
        text: str,
        voice_id: str,
        audio_format: str = "wav",
        speed: float = 1.0,
        pitch: int = 0,
        pause_style: str = "natural",
        emotion: str = "neutral",
        allow_external: bool = False,
    ) -> tuple[str, Path, str]:
        voice = get_voice(voice_id)
        can_proceed, message, status = self.validator.validate_before_generation(
            allow_external=allow_external
        )

        if not can_proceed:
            raise RuntimeError(f"Validacion previa fallo: {message}")

        audio_id = uuid4().hex
        output_path = self.output_dir / f"{audio_id}.{audio_format}"
        prepared_text = self._apply_pause_style(self._prepare_text(text), pause_style)
        prepared_text = self._apply_emotion(prepared_text, emotion)

        if voice.provider in {"piper", "coqui"}:
            wav_path = self.output_dir / f"{audio_id}.wav"
            self._synthesize_with_provider(wav_path, prepared_text, speed, voice, pitch)
            if audio_format == "mp3":
                self._convert_to_mp3(wav_path, output_path)
                wav_path.unlink(missing_ok=True)
            else:
                wav_path.replace(output_path)
            self._post_process_audio(output_path)
            return audio_id, output_path, f"{voice.provider}-{voice.id}"

        if voice.provider == "edge":
            provider_output_path = output_path
            if output_path.suffix == ".wav":
                provider_output_path = output_path.with_suffix(".mp3")

            self._synthesize_with_provider(
                provider_output_path,
                prepared_text,
                speed,
                voice,
                pitch,
            )
            if output_path.suffix == ".wav":
                self._convert_to_wav(provider_output_path, output_path)
                provider_output_path.unlink(missing_ok=True)

            self._post_process_audio(output_path)
            return audio_id, output_path, f"{voice.provider}-{voice.id}"

        if voice.provider in {"openai", "online"}:
            if not allow_external:
                raise PermissionError(
                    "Esta voz requiere permiso explicito para usar servicios externos."
                )

            provider_output_path = output_path
            if output_path.suffix == ".wav":
                provider_output_path = output_path.with_suffix(".mp3")

            self._synthesize_with_provider(provider_output_path, prepared_text, speed, voice, pitch)
            if output_path.suffix == ".wav":
                self._convert_to_wav(provider_output_path, output_path)
                provider_output_path.unlink(missing_ok=True)

            self._post_process_audio(output_path)
            return audio_id, output_path, f"{voice.provider}-{voice.id}"

        raise ValueError(f"Proveedor de voz no soportado: {voice.provider}")

    def _synthesize_with_provider(
        self,
        path: Path,
        text: str,
        speed: float,
        voice: Voice,
        pitch: int = 0,
    ) -> None:
        try:
            provider = self.providers[voice.provider]
        except KeyError as error:
            raise ValueError(f"Proveedor de voz no soportado: {voice.provider}") from error

        provider.synthesize(
            text=text,
            output_path=path,
            voice=voice,
            speed=speed,
            pitch=pitch,
        )

    def _write_piper_wav(
        self,
        path: Path,
        text: str,
        speed: float,
        model_path: Optional[Path],
        config_path: Optional[Path],
    ) -> None:
        voice = Voice(
            id="compat-piper",
            name="Compat Piper",
            locale="unknown",
            quality="unknown",
            provider="piper",
            model_path=model_path,
            config_path=config_path,
        )
        self._synthesize_with_provider(path, text, speed, voice)

    def _write_coqui_wav(self, path: Path, text: str, voice: Voice) -> None:
        self._synthesize_with_provider(path, text, 1.0, voice)

    def _write_online_audio(self, path: Path, text: str, voice: Voice) -> None:
        temp_path = path if path.suffix == ".mp3" else path.with_suffix(".mp3")
        self._synthesize_with_provider(temp_path, text, 1.0, voice)

        if path.suffix == ".wav":
            self._convert_to_wav(temp_path, path)

    def _invoke_openai_tts(self, path: Path, text: str, voice: Voice) -> None:
        self._synthesize_with_provider(path, text, 1.0, voice)

    def _convert_to_wav(self, mp3_path: Path, wav_path: Path) -> None:
        self.ffmpeg.convert_to_wav(mp3_path, wav_path)

    def _convert_to_mp3(self, wav_path: Path, mp3_path: Path) -> None:
        self.ffmpeg.convert_to_mp3(wav_path, mp3_path)

    def _post_process_audio(self, audio_path: Path) -> None:
        self.ffmpeg.post_process_audio(
            audio_path,
            normalize=self.settings.audio_normalization,
            reduce_noise=self.settings.audio_noise_reduction,
        )

    def _apply_emotion(self, text: str, emotion: str) -> str:
        normalized = text.strip()
        if emotion == "happy":
            return f"[happy] {normalized}"
        if emotion == "serious":
            return f"[serious] {normalized}"
        return normalized

    def _apply_pause_style(self, text: str, pause_style: str) -> str:
        if pause_style == "none":
            return text

        normalized = text
        normalized = normalized.replace(". ", "... ")
        normalized = normalized.replace("? ", "?... ")
        normalized = normalized.replace("! ", "!... ")

        if pause_style == "dramatic":
            normalized = normalized.replace(", ", "... ")

        return normalized

    def _prepare_text(self, text: str) -> str:
        normalized = " ".join(text.strip().split())
        if not normalized:
            return normalized

        normalized = (
            normalized.replace(" ,", ",")
            .replace(" .", ".")
            .replace(" !", "!")
            .replace(" ?", "?")
        )
        if normalized[-1] not in ".!?":
            normalized += "."
        return normalized

    def _validate_piper_files(
        self,
        model_path: Optional[Path],
        config_path: Optional[Path],
    ) -> None:
        required_paths = [self.piper_executable, model_path, config_path]
        missing_paths = [str(path) for path in required_paths if not path or not path.exists()]

        if missing_paths:
            missing = ", ".join(missing_paths)
            raise FileNotFoundError(f"Faltan archivos para Piper: {missing}")

    def _resolve_ffmpeg(self) -> str:
        return self.ffmpeg.resolve_executable()

    def get_system_status(self) -> dict:
        return self.validator.test_sistema_voz()
