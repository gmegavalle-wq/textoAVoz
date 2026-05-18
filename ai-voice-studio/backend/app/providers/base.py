from abc import ABC, abstractmethod
from pathlib import Path

from app.services.voice_catalog import Voice


class TTSProvider(ABC):
    provider_name: str

    @abstractmethod
    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: Voice,
        speed: float = 1.0,
        pitch: int = 0,
    ) -> None:
        raise NotImplementedError
