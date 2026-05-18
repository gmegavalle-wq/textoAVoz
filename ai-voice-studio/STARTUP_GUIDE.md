# 🚀 CÓMO INICIAR EL SERVIDOR ACTUALIZADO

## Opción 1: Comando Directo (Recomendado)

```bash
# En la terminal, desde el directorio del proyecto:
cd c:\Users\eccwi\OneDrive\Desktop\IA\ai-voice-studio\backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Luego abre:
- **Aplicación**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## Opción 2: Script Python (Alternativa)

```bash
# Desde el directorio raíz del proyecto
python verify_and_start.py
```

Este script:
1. ✓ Verifica que todo esté configurado correctamente
2. ✓ Confirma que los cambios se cargaron
3. ✓ Inicia el servidor automáticamente

---

## Opción 3: Script Batch (Windows)

```bash
# Doble-click en:
START_SERVER.bat
```

---

## ✅ VERIFICACIÓN RÁPIDA DE CAMBIOS

Una vez que el servidor esté corriendo, prueba:

### 1. Verificar que la API responde
```bash
curl http://localhost:8000/health
```

### 2. Probar generación local (sin API key Gemini)
```bash
curl -X POST http://localhost:8000/api/v1/content/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt":"tecnologia para creadores",
    "style":"hook",
    "platform":"shorts"
  }'
```

**Esperado**: Respuesta con ~150 palabras, NO repite "tecnologia para creadores"

### 3. Ver documentación API interactiva
```
http://localhost:8000/docs
```

---

## 🧪 QUICK TEST

Ejecuta este test rápido para confirmar los cambios:

```python
import requests
import json

# Test local generation
url = "http://localhost:8000/api/v1/content/generate"
payload = {
    "prompt": "crear videos virales",
    "style": "hook",
    "platform": "shorts"
}

response = requests.post(url, json=payload)
result = response.json()

print(f"Status: {response.status_code}")
print(f"Provider: {result['provider']}")
print(f"Longitud: {len(result['text'])} caracteres")
print(f"\nContenido:\n{result['text'][:200]}...")

# Validaciones
assert result['provider'] in ['local-template', 'gemini'], "Provider inválido"
assert len(result['text']) > 100, "Contenido muy corto"
assert "crear videos virales" not in result['text'][:100], "Repite instrucción!"
print("\n✅ Todas las validaciones pasaron!")
```

---

## 📊 CAMBIOS APLICADOS EN EJECUCIÓN

El servidor ahora refleja:

### ✓ Parámetros Gemini Mejorados
- temperature: 1.1 (creatividad)
- maxOutputTokens: 2500 (capacidad)
- topP: 0.95 (diversidad)

### ✓ Configuración Actualizada
- ai_max_output_chars: 3500 (fue 1200)

### ✓ Prompt Rediseñado
- 29 líneas estructuradas
- Instrucciones explícitas: "NUNCA repitas"
- Estructura obligatoria: Hook-Desarrollo-Tensión-Cierre

### ✓ Plantillas Expandidas
- 7 estilos × 120-165 palabras cada uno
- Narrativa completa en cada una

### ✓ Limpieza Inteligente
- No trunca a mitad de oración
- Preserva párrafos
- Trunca en último punto

---

## 🆘 TROUBLESHOOTING

### Error: "ModuleNotFoundError"
```bash
# Verifica que estás en el directorio correcto
cd c:\Users\eccwi\OneDrive\Desktop\IA\ai-voice-studio\backend

# Instala dependencias si es necesario
pip install -r ../requirements.txt
```

### Error: "Port already in use"
```bash
# Usa otro puerto:
python -m uvicorn app.main:app --reload --port 8001
```

### Error: "Python not found"
```bash
# Asegúrate de estar en el virtual environment
# Si no, actívalo:
..\\.venv\\Scripts\\activate
```

---

## 📚 DOCUMENTACIÓN

Ver en el proyecto:
- **STATUS_REPORT.md** - Resumen de cambios
- **IMPROVEMENTS_SUMMARY.md** - Detalles técnicos
- **QUICK_REFERENCE.md** - Referencia rápida
- **IMPLEMENTATION_GUIDE.md** - Guía completa

---

**Status**: ✅ Sistema actualizado y listo para usar
**Fecha**: 18 de mayo 2026
