from app.domain.audio import GeneratedAudio
from app.schemas.tts import TTSRequest
from app.services.voice_manager import VoiceManager


class TTSGenerationService:
    def __init__(self, voice_manager: VoiceManager) -> None:
        self.voice_manager = voice_manager

    def generate(self, payload: TTSRequest) -> GeneratedAudio:
        audio_id, audio_path, engine = self.voice_manager.generar_audio_realista(
            texto=payload.text,
            voz_seleccionada=payload.voice,
            emocion=payload.emotion,
            formato=payload.format,
            speed=payload.speed,
            pitch=payload.pitch,
            pause_style=payload.pause_style,
            allow_external=payload.allow_external,
        )

        return GeneratedAudio(
            id=audio_id,
            text_preview=payload.text[:120],
            path=audio_path,
            engine=engine,
            voice=payload.voice,
        )
