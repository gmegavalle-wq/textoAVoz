import logging
import subprocess
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status

from app.api.deps import (
    get_audio_job_manager,
    get_tts_generation_service,
    get_voice_manager,
    get_voice_validator,
)
from app.core.config import get_settings
from app.jobs.audio_jobs import AudioJobManager
from app.schemas.tts import (
    LoadVoiceRequest,
    SetVoiceRequest,
    TTSJobCreateResponse,
    TTSJobStatusResponse,
    TTSRequest,
    TTSResponse,
    VoiceResponse,
)
from app.schemas.voice_status import SystemStatus, TestGenerationResult, ValidationResponse
from app.services.voice_manager import VoiceManager
from app.services.tts_generation_service import TTSGenerationService
from app.services.voice_validator import VoiceSystemValidator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tts", tags=["Text to Speech"])


@router.post("/generate", response_model=TTSResponse, status_code=status.HTTP_201_CREATED)
def generate_speech(
    payload: TTSRequest,
    request: Request,
    generation_service: TTSGenerationService = Depends(get_tts_generation_service),
) -> TTSResponse:
    settings = get_settings()

    if len(payload.text) > settings.max_text_length:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"El texto supera el limite de {settings.max_text_length} caracteres.",
        )

    try:
        generated_audio = generation_service.generate(payload)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error),
        ) from error
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        ) from error
    except (subprocess.CalledProcessError, RuntimeError) as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        ) from error
    except Exception as error:
        logger.exception("Unexpected error generating speech")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno al generar audio.",
        ) from error

    audio_url = str(request.url_for("download_output", filename=generated_audio.filename))
    return generated_audio.to_response(audio_url=audio_url)


@router.post(
    "/generate/jobs",
    response_model=TTSJobCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def enqueue_speech_generation(
    payload: TTSRequest,
    request: Request,
    background_tasks: BackgroundTasks,
    job_manager: AudioJobManager = Depends(get_audio_job_manager),
) -> TTSJobCreateResponse:
    settings = get_settings()

    if len(payload.text) > settings.max_text_length:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"El texto supera el limite de {settings.max_text_length} caracteres.",
        )

    job_id = job_manager.create_job()
    background_tasks.add_task(job_manager.generate_speech, job_id, payload)
    status_url = str(request.url_for("get_generation_job", job_id=job_id))

    return TTSJobCreateResponse(
        job_id=job_id,
        status="queued",
        status_url=status_url,
    )


@router.get(
    "/generate/jobs/{job_id}",
    response_model=TTSJobStatusResponse,
    name="get_generation_job",
)
def get_generation_job(
    job_id: str,
    job_manager: AudioJobManager = Depends(get_audio_job_manager),
) -> TTSJobStatusResponse:
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Trabajo de audio no encontrado.",
        )

    return TTSJobStatusResponse(**job)


@router.get("/voices", response_model=list[VoiceResponse])
def get_voices(
    voice_manager: VoiceManager = Depends(get_voice_manager),
) -> list[VoiceResponse]:
    return [
        VoiceResponse(
            id=voice.id,
            name=voice.name,
            locale=voice.locale,
            quality=voice.quality,
            provider=voice.provider,
            available=voice.available,
            supported_emotions=list(voice.supported_emotions),
        )
        for voice in voice_manager.listar_voces_disponibles()
    ]


@router.post("/voice/set")
def set_active_voice(
    payload: SetVoiceRequest,
    voice_manager: VoiceManager = Depends(get_voice_manager),
) -> dict[str, str]:
    try:
        voice = voice_manager.cambiar_voz_en_tiempo_real(payload.voice)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    return {"active_voice": voice.id, "provider": voice.provider}


@router.post("/voice/load")
def load_voice(
    payload: LoadVoiceRequest,
    voice_manager: VoiceManager = Depends(get_voice_manager),
) -> dict[str, str | bool]:
    try:
        voice = voice_manager.descargar_o_cargar_modelos_de_voz(
            payload.voice,
            allow_external=payload.allow_external,
        )
    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error),
        ) from error
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error),
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error

    return {
        "loaded_voice": voice.id,
        "provider": voice.provider,
        "available": voice.available,
    }


@router.get("/system-status", response_model=SystemStatus)
def get_system_status(
    voice_validator: VoiceSystemValidator = Depends(get_voice_validator),
) -> SystemStatus:
    return voice_validator.test_sistema_voz()


@router.post("/test-generation")
def test_generation(
    payload: dict[str, Any] | None = None,
    voice_validator: VoiceSystemValidator = Depends(get_voice_validator),
) -> TestGenerationResult:
    texto = payload.get("text", "Test") if payload else "Test"

    success, message = voice_validator.test_generation_dry_run(texto)
    status_data = voice_validator.test_sistema_voz()

    return TestGenerationResult(
        success=success,
        message=message,
        status=status_data,
    )


@router.post("/validate-before-generation")
def validate_before_generation(
    payload: dict[str, Any] | None = None,
    voice_validator: VoiceSystemValidator = Depends(get_voice_validator),
) -> ValidationResponse:
    allow_external = payload.get("allow_external", False) if payload else False

    can_proceed, message, status_data = voice_validator.validate_before_generation(
        allow_external=allow_external
    )

    return ValidationResponse(
        can_proceed=can_proceed,
        message=message,
        risk_level=status_data.get("risk_level"),
        status=status_data,
    )
