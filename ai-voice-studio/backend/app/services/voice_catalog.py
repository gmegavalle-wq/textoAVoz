from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from app.core.config import get_settings


@dataclass(frozen=True)
class Voice:
    id: str
    name: str
    locale: str
    quality: str
    provider: str
    model_path: Optional[Path] = None
    config_path: Optional[Path] = None
    api_voice_name: Optional[str] = None
    download_url: Optional[str] = None
    supported_emotions: tuple[str, ...] = ("neutral", "happy", "serious")

    @property
    def available(self) -> bool:
        if self.provider == "edge":
            try:
                import edge_tts  # noqa: F401
                return True
            except ImportError:
                return False

        if self.provider in {"openai", "online"}:
            settings = get_settings()
            return bool(settings.tts_api_key and settings.allow_external_voices)

        return bool(
            self.model_path
            and self.config_path
            and self.model_path.exists()
            and self.config_path.exists()
        )


def _format_voice_name(voice_id: str) -> str:
    parts = voice_id.split("-")
    if len(parts) < 2:
        return voice_id

    locale = parts[0]
    label = " ".join(parts[1:-1]).replace("_", " ").title()
    special_cases = {
        "Mls 10246": "MLS 10246",
        "Carlfm": "CarlFM",
        "Davefx": "DaveFX",
    }
    label = special_cases.get(label, label)
    locale_names = {"es_ES": "Español ES", "es_MX": "Español MX"}
    return f"{label} - {locale_names.get(locale, locale)}"


def _load_local_voices() -> dict[str, Voice]:
    settings = get_settings()
    voices_dir = settings.voices_dir
    voices: dict[str, Voice] = {}

    for model_path in sorted(voices_dir.glob("*.onnx")):
        config_path = model_path.with_suffix(".onnx.json")
        if not config_path.exists():
            continue

        voice_id = model_path.stem
        parts = voice_id.split("-")
        locale = parts[0] if parts else "unknown"
        quality = parts[-1] if len(parts) > 1 else "unknown"

        voices[voice_id] = Voice(
            id=voice_id,
            name=_format_voice_name(voice_id),
            locale=locale,
            quality=quality,
            provider="piper",
            model_path=model_path,
            config_path=config_path,
        )

    return voices


def _edge_creator_voices() -> dict[str, Voice]:
    return {
        "edge-storyteller": Voice(
            id="edge-storyteller",
            name="Voz storyteller",
            locale="es-MX",
            quality="creator",
            provider="edge",
            api_voice_name="es-MX-DaliaNeural",
        ),
        "edge-epic": Voice(
            id="edge-epic",
            name="Voz epica",
            locale="es-ES",
            quality="creator",
            provider="edge",
            api_voice_name="es-ES-AlvaroNeural",
        ),
        "edge-soft-female": Voice(
            id="edge-soft-female",
            name="Voz femenina suave",
            locale="es-ES",
            quality="creator",
            provider="edge",
            api_voice_name="es-ES-ElviraNeural",
        ),
        "edge-motivational": Voice(
            id="edge-motivational",
            name="Voz motivacional",
            locale="es-MX",
            quality="creator",
            provider="edge",
            api_voice_name="es-MX-JorgeNeural",
        ),
        "edge-mysterious": Voice(
            id="edge-mysterious",
            name="Voz misteriosa",
            locale="es-ES",
            quality="creator",
            provider="edge",
            api_voice_name="es-ES-ElviraNeural",
        ),
        "edge-tiktok-narrative": Voice(
            id="edge-tiktok-narrative",
            name="Voz narrativa TikTok",
            locale="es-MX",
            quality="creator",
            provider="edge",
            api_voice_name="es-MX-DaliaNeural",
        ),
        "edge-documentary": Voice(
            id="edge-documentary",
            name="Voz documental",
            locale="es-ES",
            quality="creator",
            provider="edge",
            api_voice_name="es-ES-AlvaroNeural",
        ),
        "edge-tech": Voice(
            id="edge-tech",
            name="Voz tecnologica",
            locale="es-US",
            quality="creator",
            provider="edge",
            api_voice_name="es-US-AlonsoNeural",
        ),
    }


def _external_voice_catalog() -> dict[str, Voice]:
    settings = get_settings()
    
    if not settings.tts_api_key:
        return {}
    
    return {
        "openai-luna": Voice(
            id="openai-luna",
            name="Luna - Voz AI Realista",
            locale="es_ES",
            quality="ultra",
            provider="openai",
            api_voice_name="luna",
        ),
        "openai-mateo": Voice(
            id="openai-mateo",
            name="Mateo - Voz AI Natural",
            locale="es_MX",
            quality="ultra",
            provider="openai",
            api_voice_name="mateo",
        ),
    }


def _load_voices() -> dict[str, Voice]:
    voices = _edge_creator_voices()
    voices.update(_load_local_voices())
    voices.update(_external_voice_catalog())
    return voices


def get_voice(voice_id: str) -> Voice:
    voices = _load_voices()
    try:
        return voices[voice_id]
    except KeyError as error:
        raise ValueError(f"Voz no soportada: {voice_id}") from error


def list_voices() -> list[Voice]:
    return list(_load_voices().values())
