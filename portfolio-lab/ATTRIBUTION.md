# Origen y alcance

Autor del proyecto original: Gueremy Barrientos.
Fuente revisada: https://github.com/Gueremy/trampaingles/tree/59f6decfb6c4ca6bad07a8a44f746a2004d0964b

Se revisaron `context_manager.py`, `audio_service.py`, `capture_service.py` y `ai_client.py`. Esta adaptación retoma el flujo imagen/audio → texto → contexto. Sustituye los prompts orientados a exámenes y la captura automática por archivos elegidos explícitamente y memoria opcional por pestaña. No incorpora mecanismos de ocultamiento.

La interfaz reutiliza la hoja de estilos de `ContextAI-preview.html`, recuperada de los avances del propietario. El backend de esta versión es nuevo: el ZIP v0.2 no pudo materializarse por un fallo DNS. No se afirma haber comparado o incorporado ese ZIP. Antes de fusionar con v0.2 se deben contrastar sus fuentes.
