import asyncio
from pathlib import Path

import edge_tts

from app.providers.base import TTSProvider
from app.services.voice_catalog import Voice


class EdgeTTSProvider(TTSProvider):
    provider_name = "edge"

    def synthesize(
        self,
        text: str,
        output_path: Path,
        voice: Voice,
        speed: float = 1.0,
        pitch: int = 0,
    ) -> None:
        voice_name = voice.api_voice_name or voice.id
        rate = self._format_rate(speed)
        pitch_value = self._format_pitch(pitch)

        async def _save() -> None:
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice_name,
                rate=rate,
                pitch=pitch_value,
            )
            await communicate.save(str(output_path))

        asyncio.run(_save())

    def _format_rate(self, speed: float) -> str:
        percent = round((speed - 1.0) * 100)
        return f"{percent:+d}%"

    def _format_pitch(self, pitch: int) -> str:
        return f"{pitch:+d}Hz"
