# AI Voice Studio - Síntesis de Voz Local con IA

![Status](https://img.shields.io/badge/Status-Stable-green)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.136.1-009688)

Aplicación profesional local para generación de síntesis de voz con IA usando Piper TTS, con soporte para emociones, control de velocidad y múltiples motores de TTS.

## 🚀 Inicio Rápido (60 segundos)

```bash
# 1. Backend - instalar dependencias
cd backend
pip install -r ../requirements.txt

# 2. Ejecutar servidor FastAPI
python -m uvicorn app.main:app --reload

# 3. Abrir en navegador
# http://localhost:8000
```

✨ **¡Ya está!** Interfaz web lista para usar.

## ✨ Características

- ✅ **Síntesis de voz local** con Piper TTS (sin APIs externas)
- ✅ **Control de velocidad** (0.7x - 1.3x)
- ✅ **Emociones** (neutral, happy, serious)
- ✅ **Múltiples formatos** (WAV, MP3)
- ✅ **Validación de recursos** previo a generación
- ✅ **API REST** con FastAPI
- ✅ **Interfaz web** moderna e intuitiva
- ✅ **Voces AI realistas** externas (OpenAI, opcional)
- ✅ **Monitoreo del sistema** (CPU, memoria, disco)

## 📚 Comandos Principales

```bash
# Arrancar servidor (desde backend/)
python -m uvicorn app.main:app --reload

# API Documentation (en navegador)
http://localhost:8000/docs

# Health check
curl http://localhost:8000/health

# Generar audio
curl -X POST http://localhost:8000/api/v1/tts/generate \
  -H "Content-Type: application/json" \
  -d '{"text":"Hola mundo","voice":"es_ES-sharvard-medium","format":"mp3","speed":1.0}'
```

## 🔗 Endpoints Principales

| Método | Endpoint | Descripción |
|--------|----------|------------|
| GET | `/health` | Health check |
| GET | `/api/v1/tts/voices` | Listar voces disponibles |
| GET | `/api/v1/tts/system-status` | Estado del sistema |
| POST | `/api/v1/tts/generate` | **Generar audio** ⭐ |
| POST | `/api/v1/tts/test-generation` | Prueba dry-run |

## 📋 Requisitos Mínimos

- **Python**: 3.10 o superior
- **RAM**: 2GB disponible
- **CPU**: 2 cores
- **Disco**: 1GB libre
- **SO**: Windows / Linux / macOS
- **Piper TTS**: Instalado (`pip install piper-tts`)
- **FFmpeg**: Instalado (para MP3)

## ⚙️ Configuración

### Variables de Entorno (`.env`)

```env
# Piper TTS
PIPER_EXECUTABLE=.venv/Scripts/piper.exe
PIPER_MODEL=storage/voices/es_ES-sharvard-medium.onnx

# FFmpeg
FFMPEG_EXECUTABLE=ffmpeg

# General
MAX_TEXT_LENGTH=5000
SAFE_MODE_ENABLED=true
MIN_MEMORY_GB=1.0

# APIs Externas (opcional)
ALLOW_EXTERNAL_VOICES=false
TTS_API_PROVIDER=openai
TTS_API_KEY=tu_clave_openai
```

## 📁 Estructura del Proyecto

```
ai-voice-studio/
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app
│   │   ├── core/config.py        # Configuración
│   │   ├── api/v1/tts.py         # Endpoints
│   │   ├── services/
│   │   │   ├── audio_service.py     # Generación audio
│   │   │   ├── voice_manager.py     # Gestión voces
│   │   │   ├── voice_validator.py   # Validación sistema
│   │   │   └── voice_catalog.py     # Catálogo voces
│   │   └── schemas/              # Pydantic models
│   ├── tests/                    # Tests automatizados
│   └── requirements.txt
├── frontend/static/              # Interfaz web
│   ├── index.html
│   ├── style.css
│   └── script.js
├── storage/
│   ├── voices/                   # Modelos Piper
│   └── outputs/                  # Audio generado
└── README.md
```

## 🧪 Testing

```bash
cd backend

# Instalar dependencias de test
pip install pytest pytest-asyncio

# Correr tests
pytest tests/ -v

# Con cobertura
pytest tests/ --cov=app
```

## 🐛 Troubleshooting

**Error: "piper command not found"**
```bash
pip install piper-tts
```

**Error: "FFmpeg not found"**
```bash
# Windows
winget install Gyan.FFmpeg

# Linux
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

**Error: ImportError en imports**
```bash
# Asegúrate de estar en directorio correcto
cd backend
python -m uvicorn app.main:app
```

## 🔐 Configuración de Voces Externas

Para usar voces AI realistas de OpenAI:

```env
TTS_API_PROVIDER=openai
TTS_API_KEY=sk-proj-xxxxx
ALLOW_EXTERNAL_VOICES=true
```

⚠️ **Advertencia**: Esto envía datos a proveedores externos y puede generar costos.

## 📖 Documentación Adicional

- [Guía completa de voces AI](docs/ai-voices.md)
- [API Documentation](http://localhost:8000/docs)
- [OpenAPI Schema](http://localhost:8000/openapi.json)

## 📊 Estado del Proyecto

✅ **Proyecto Estabilizado** 
- Todas las reparaciones completadas (13/13)
- Imports arreglados
- Recursión eliminada
- Schemas alineados
- Speed parameter funcional
- Ready for production use

**Última actualización**: 2026-05-13  
**Python**: 3.10+
