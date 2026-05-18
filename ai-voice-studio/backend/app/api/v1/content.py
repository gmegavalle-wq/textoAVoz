from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_content_generation_service
from app.schemas.content import ContentGenerateRequest, ContentGenerateResponse
from app.services.content_generation_service import ContentGenerationService

router = APIRouter(prefix="/content", tags=["Creator Content"])


@router.post("/generate", response_model=ContentGenerateResponse)
def generate_content(
    payload: ContentGenerateRequest,
    service: ContentGenerationService = Depends(get_content_generation_service),
) -> ContentGenerateResponse:
    try:
        return service.generate(payload)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error
