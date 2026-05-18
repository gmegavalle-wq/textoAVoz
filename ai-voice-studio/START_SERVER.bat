@echo off
REM ========================================
REM AI Voice Studio - Startup Script
REM ========================================

echo.
echo ========================================
echo   AI Voice Studio Backend
echo ========================================
echo.

REM Navigate to backend directory
cd /d "c:\Users\eccwi\OneDrive\Desktop\IA\ai-voice-studio\backend"

if errorlevel 1 (
    echo Error: No se pudo acceder al directorio del backend
    pause
    exit /b 1
)

echo Directorio actual: %cd%
echo.

REM Check if venv is activated or Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python no esta disponible en el PATH
    echo Intenta activar el virtual environment
    pause
    exit /b 1
)

echo Python encontrado: 
python --version
echo.

echo ========================================
echo Iniciando FastAPI Server...
echo ========================================
echo.
echo Servidor disponible en:
echo   - http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo   - Health: http://localhost:8000/health
echo.
echo Presiona Ctrl+C para detener el servidor
echo.

REM Start the server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

if errorlevel 1 (
    echo.
    echo Error al iniciar el servidor
    pause
    exit /b 1
)
