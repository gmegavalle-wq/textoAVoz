# Arquitectura Inicial

## Capas

- `api`: recibe solicitudes HTTP y valida entrada/salida.
- `schemas`: define contratos de datos con Pydantic.
- `services`: contiene logica de negocio, audio y motores TTS.
- `core`: configuracion compartida de la aplicacion.
- `storage`: archivos generados, voces de referencia y temporales.

## Roadmap tecnico

1. Validar flujo web -> API -> audio local.
2. Integrar Piper TTS como primer motor real.
3. Agregar exportacion MP3 real con FFmpeg.
4. Agregar selector de voces en espanol.
5. Integrar XTTS para voz multilingue y futuras referencias de voz.
6. Preparar cola de trabajos para audios largos.
