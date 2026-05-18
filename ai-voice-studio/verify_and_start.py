#!/usr/bin/env python
"""Quick verification and startup"""
import os
import sys

# Add backend to path
backend_path = r"c:\Users\eccwi\OneDrive\Desktop\IA\ai-voice-studio\backend"
sys.path.insert(0, backend_path)

print("\n" + "="*60)
print("  🚀 AI VOICE STUDIO - VERIFICACIÓN E INICIO")
print("="*60 + "\n")

# 1. Verify imports
print("1️⃣  Verificando importaciones...")
try:
    from app.core.config import get_settings
    settings = get_settings()
    print("   ✓ Config cargada correctamente")
    print(f"   • App: {settings.app_name}")
    print(f"   • Environment: {settings.app_env}")
    print(f"   • API Prefix: {settings.api_prefix}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# 2. Verify main app
print("\n2️⃣  Verificando aplicación FastAPI...")
try:
    from app.main import app
    print("   ✓ Aplicación FastAPI cargada")
    print(f"   • Rutas registradas: {len(app.routes)}")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# 3. Verify content generation service changes
print("\n3️⃣  Verificando cambios en generación de contenido...")
try:
    from app.services.content_generation_service import ContentGenerationService
    from app.schemas.content import ContentGenerateRequest
    
    service = ContentGenerationService(settings)
    payload = ContentGenerateRequest(
        prompt="prueba",
        style="hook",
        platform="shorts"
    )
    
    # Test local generation
    result = service.generate(payload)
    print("   ✓ Servicio de generación funcional")
    print(f"   • Provider: {result.provider}")
    print(f"   • Longitud: {len(result.text)} caracteres")
    print(f"   • Límite: {settings.ai_max_output_chars} caracteres")
    
    if len(result.text) > 100:
        print("   ✓ Contenido expandido correctamente")
    else:
        print("   ⚠️  Contenido parece corto")
    
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 4. Ready to launch
print("\n" + "="*60)
print("  ✅ TODAS LAS VERIFICACIONES PASADAS")
print("="*60 + "\n")

print("📡 Iniciando servidor en http://localhost:8000")
print("📚 API Docs en http://localhost:8000/docs")
print("⏹️  Presiona Ctrl+C para detener\n")

# Start uvicorn
try:
    import uvicorn
    os.chdir(backend_path)
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
except KeyboardInterrupt:
    print("\n✋ Servidor detenido")
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
