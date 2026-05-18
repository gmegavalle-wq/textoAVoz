import subprocess
from pathlib import Path
from typing import Optional

from app.providers.base import TTSProvider
from app.services.voice_catalog import Voice


class PiperProvider(TTSProvider):
    provider_name = "piper"

    def __init__(self, executable: Path) -> None:
        self.executable = executable

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: Voice,
        speed: float = 1.0,
        pitch: int = 0,
    ) -> None:
        self._validate_files(voice.model_path, voice.config_path)

        length_scale = round(max(0.8, min(1.2, 1 / speed)), 3)
        command = [
            str(self.executable),
            "-m",
            str(voice.model_path),
            "-c",
            str(voice.config_path),
            "-f",
            str(output_path),
            "--length-scale",
            str(length_scale),
        ]

        subprocess.run(
            command,
            input=text,
            text=True,
            check=True,
            capture_output=True,
        )

    def _validate_files(
        self,
        model_path: Optional[Path],
        config_path: Optional[Path],
    ) -> None:
        required_paths = [self.executable, model_path, config_path]
        missing_paths = [str(path) for path in required_paths if not path or not path.exists()]

        if missing_paths:
            missing = ", ".join(missing_paths)
            raise FileNotFoundError(f"Faltan archivos para Piper: {missing}")
