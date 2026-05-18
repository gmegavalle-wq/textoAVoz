from dataclasses import dataclass
from pathlib import Path

from app.schemas.tts import TTSResponse


@dataclass(frozen=True)
class GeneratedAudio:
    id: str
    text_preview: str
    path: Path
    engine: str
    voice: str

    @property
    def filename(self) -> str:
        return self.path.name

    @property
    def format(self) -> str:
        return self.path.suffix.replace(".", "")

    def to_response(self, audio_url: str) -> TTSResponse:
        return TTSResponse(
            id=self.id,
            text_preview=self.text_preview,
            audio_url=audio_url,
            format=self.format,
            engine=self.engine,
            voice=self.voice,
        )
