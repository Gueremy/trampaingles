# ContextAI 0.3 · productividad con control visible

Organiza notas y procesa archivos autorizados. Interfaz web y cliente Tkinter, sin captura de pantalla o micrófono automática. Autor: Gueremy Barrientos. Ver ATTRIBUTION.md.

## Ejecutar

Python 3.12 o superior. La validación local de esta entrega utilizó Python 3.14.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8765 --no-proxy-headers
```

Abrir http://127.0.0.1:8765. Alternativamente `python launch.py` inicia el servidor de loopback y la aplicación visible de escritorio; cerrar la ventana detiene ese servidor.

## Capacidades y límites

| Función | Implementación | Requisito |
|---|---|---|
| Resumen y tareas | Extracción determinista por reglas | Integrada, sin API |
| OCR | Tesseract con proceso limitado a 25 s | Ejecutable Tesseract instalado; Dockerfile lo incluye |
| Audio | Faster Whisper CPU INT8, WAV PCM ≤60 s | requirements-audio.txt y modelo local ya descargado |
| Traducción/explicación | Adaptador Ollama local | ENABLE_LOCAL_LLM=1 y modelo instalado |
| Memoria | sessionStorage opcional y borrado visible | Pestaña actual; nunca compartida en backend |
| Escritorio | Tkinter y servidor loopback | launch.py; distribución todavía experimental |

`/health` informa disponibilidad de cada motor. Que exista un adaptador no acredita inferencia real. OCR Windows es experimental, opt-in mediante ENABLE_WINDOWS_OCR=1, y exige que la política del equipo permita el script; no cambies ni eludas la política para ejecutarlo. Windows mantuvo ese bloqueo. En CI Linux aislado se validaron Tesseract, Whisper y una muestra de traduccion con Ollama. La transcripción real se verificó con voz sintética de prueba, no con grabaciones privadas.

Whisper busca el modelo tiny completo en la caché estándar de Hugging Face o en WHISPER_MODEL_PATH. No descarga pesos ni llama a proveedores de pago. El LLM únicamente puede conectarse a 127.0.0.1:11434, nunca a una URL introducida por usuarios.

## Privacidad y seguridad

No se guardan archivos, texto ni historial en el servidor. OCR usa un directorio temporal que se elimina al terminar. Audio se procesa en memoria. Sin telemetría ni claves en frontend. Memoria del navegador opt-in por pestaña. Usa exclusivamente contenido autorizado y sin información sensible en una demo pública.

Límites: 12 MB por petición, 8 MB por imagen, 10 megapíxeles, 10 MB y 60 s de audio, 20.000 caracteres, 60 peticiones por cliente/minuto, una transcripción y un OCR concurrentes. Cabeceras CSP y bloqueo de escrituras de otro origen. Un único worker; el rate limit es de proceso. No usar como servicio multiusuario de producción sin autenticación, proxy y límites distribuidos.

## Pruebas

`python -m pytest tests -q`. Ver RESULTADOS_PRUEBAS.md para resultados de esta revisión. Las pruebas automáticas de API no sustituyen pruebas visuales ni de distribución.

## Render

Demo pública verificada: https://gbdev-contextai-demo.onrender.com . Organizador, OCR Tesseract, memoria y borrado pasaron una prueba remota con seis resoluciones. Audio y LLM no están habilitados en este servicio gratuito; se validaron como motores locales en CI.

Dockerfile con Tesseract, usuario sin privilegios y servidor sobre PORT. Whisper/LLM desactivados sin modelos. No declarar esas capacidades en Render sin verificar recursos e inferencia remota. Publicar desde un repositorio independiente; pendiente crearlo porque la conexión disponible no expone creación de repositorios y el navegador no tenía sesión GitHub. No se modificó main del proyecto original ni se creó un servicio de pago.

## CI aislado

Fuentes candidatas en qa/contextai-lab/portfolio-lab del repositorio original, sin cambios a main. El workflow prueba motores Linux y navegador con contenido sintetico. PyAV se fija en 17.0.1, la version utilizada por la prueba local; PyAV 19 rompe el decodificador de Faster Whisper 1.2.1. Esta rama no sustituye al repositorio independiente final.

CI verificado: https://github.com/Gueremy/trampaingles/actions/runs/48441587513 (17 pruebas API, motores reales y seis resoluciones). Artefacto con capturas/video: https://github.com/Gueremy/trampaingles/actions/runs/48441587513/artifacts/16352940629 . El LLM admite 4.000 caracteres y usa instrucciones de transformacion explicitas; una muestra aprobada no certifica calidad general de traduccion.

Evidencia de la versión pública: https://github.com/Gueremy/trampaingles/actions/runs/48473688151/artifacts/16367631064 . Esta evidencia contiene capturas y video reales de Render.
