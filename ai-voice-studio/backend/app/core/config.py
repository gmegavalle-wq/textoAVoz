from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "AI Voice Studio"
    app_env: str = "local"
    api_prefix: str = "/api/v1"
    storage_dir: Path = Path("storage")
    outputs_dir: Path = Path("storage/outputs")
    voices_dir: Path = Path("storage/voices")
    piper_executable: Path = Path(".venv/Scripts/piper.exe")
    piper_model: Path = Path("storage/voices/es_ES-sharvard-medium.onnx")
    piper_config: Path = Path("storage/voices/es_ES-sharvard-medium.onnx.json")
    ffmpeg_executable: str = "ffmpeg"
    enable_coqui: bool = False
    tts_api_provider: str = "openai"
    tts_api_key: str | None = None
    allow_external_voices: bool = False
    online_tts_model: str = "gpt-4o-mini-tts"
    audio_normalization: bool = True
    audio_noise_reduction: bool = True
    ai_provider: str = "local"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-1.5-flash"
    ai_max_output_chars: int = Field(default=3500, ge=500, le=10000)
    max_text_length: int = Field(default=5000, ge=1, le=20000)
    # Sistema de seguridad y pruebas
    safe_mode_enabled: bool = True
    min_memory_gb: float = 1.0
    min_disk_space_mb: float = 500.0
    max_cpu_usage_percent: int = 85
    enable_dry_run_tests: bool = True
    audio_job_ttl_seconds: int = Field(default=3600, ge=60, le=86400)

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def resolve_project_paths(self) -> "Settings":
        self.storage_dir = self._resolve_project_path(self.storage_dir)
        self.outputs_dir = self._resolve_project_path(self.outputs_dir)
        self.voices_dir = self._resolve_project_path(self.voices_dir)
        self.piper_executable = self._resolve_project_path(self.piper_executable)
        self.piper_model = self._resolve_project_path(self.piper_model)
        self.piper_config = self._resolve_project_path(self.piper_config)
        return self

    @property
    def project_root(self) -> Path:
        return PROJECT_ROOT

    def _resolve_project_path(self, path: Path) -> Path:
        if path.is_absolute():
            return path
        return PROJECT_ROOT / path

    # Propiedad para referencia de modelos Piper
    @property
    def PIPER_MODEL_PATH(self) -> Path:
        return self.piper_model


@lru_cache
def get_settings() -> Settings:
    return Settings()
