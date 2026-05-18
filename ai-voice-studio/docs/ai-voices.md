# Voces AI Realistas

Este documento explica cómo usar las voces de inteligencia artificial altamente realistas integradas en AI Voice Studio.

## Voces disponibles

### Voces locales (offline)
- **Piper TTS**: Voces ligeras y rápidas, calidad media-alta
  - Sharvard (recomendada para naturalidad)
  - DaveFX, CarlFM, MLS 10246, Ald

### Voces externas (online)
- **OpenAI TTS**: Voces ultra-realistas con calidad humana
  - Luna: Voz femenina española
  - Mateo: Voz masculina mexicano

## Configuración

### Para voces locales
No requieren configuración adicional. Las voces se detectan automáticamente desde `storage/voices/`.

### Para voces externas
1. Crea un archivo `.env` en la raíz del proyecto
2. Copia las variables de `.env.example`
3. Configura tu clave API de OpenAI:

```env
TTS_API_PROVIDER=openai
TTS_API_KEY=tu_clave_api_real
ALLOW_EXTERNAL_VOICES=true
```

## Uso en la interfaz

1. **Selecciona voz**: Elige entre voces locales o externas
2. **Autorización**: Para voces externas, marca "Autorizar voces externas de IA"
3. **Emoción**: Selecciona neutral, feliz o serio (si soportado)
4. **Generar**: El sistema pedirá confirmación antes de usar servicios externos

## Seguridad y privacidad

- Las voces externas solo se activan con permiso explícito
- Los datos se envían a proveedores externos (OpenAI)
- Puede generar costos según el uso de la API
- Las voces locales no requieren conexión a internet

## Calidad de audio

- **Normalización**: Ajusta niveles de volumen automáticamente
- **Reducción de ruido**: Elimina artefactos de fondo
- **Formato**: MP3 optimizado para web

## Solución de problemas

### Voces externas no aparecen
- Verifica que `ALLOW_EXTERNAL_VOICES=true` en `.env`
- Confirma que la clave API es válida
- Revisa la conexión a internet

### Error al generar audio
- Para voces locales: Verifica archivos `.onnx` y `.onnx.json`
- Para voces externas: Confirma clave API y permisos

### Audio suena robótico
- Prueba voces de mayor calidad (medium/ultra)
- Ajusta velocidad entre 0.8-1.2
- Usa emoción "neutral" para mejor resultado