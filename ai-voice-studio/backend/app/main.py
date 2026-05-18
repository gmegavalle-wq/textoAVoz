from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.infrastructure.file_storage import OutputStorage

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Aplicacion profesional local para texto a voz con IA.",
)

app.include_router(api_router, prefix=settings.api_prefix)

frontend_dir = settings.project_root / "frontend/static"
outputs_dir = settings.outputs_dir
output_storage = OutputStorage(outputs_dir)

app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(frontend_dir / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name}


@app.get("/outputs/{filename}", name="download_output", include_in_schema=False)
def download_output(filename: str) -> FileResponse:
    try:
        output_path = output_storage.resolve_output(filename)
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Archivo no encontrado.",
        ) from error

    return FileResponse(output_path)
