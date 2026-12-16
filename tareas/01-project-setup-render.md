# 01 — Setup Base del Proyecto y Configuración Render

## Problem Statement & Goals
Inicializar la estructura base del repositorio `invest-app` con las dependencias exactas, configuración de contenedor y archivos de despliegue necesarios para ejecutar el servicio localmente y desplegarlo sin fricción en Render.

## Non-Goals & Constraints
* No implementar lógica de negocio ni endpoints todavía.
* Mantener dependencias livianas con *wheels* precompilados (`fastapi`, `uvicorn`, `python-multipart`, `numpy`, `pandas`, `scipy`, `pytest`, `httpx`).
* No incluir el `README.md` final todavía (se redacta al cierre en la tarea 05).

## Technical Architecture & Files
* `.gitignore`: ignorar `.venv/`, `__pycache__/`, `.pytest_cache/`, `.env`, archivos temporales.
* `requirements.txt`: versiones acotadas y estables de runtime y testing.
* `Dockerfile`: imagen base `python:3.11-slim`, instalación de `requirements.txt`, exposición de puerto `8000` (o `$PORT` de Render) y comando `uvicorn app.main:app`.
* `render.yaml`: blueprint declarativo para Web Service en Render (plan free, Docker o Python).
* `app/__init__.py` y `tests/__init__.py`: paquetes vacíos iniciales.

## Acceptance Criteria & Test Strategy
* El entorno virtual local instala `requirements.txt` sin errores de compilación.
* `docker build` (si hay Docker disponible) o `uvicorn` arranca sin errores de importación.
* Estructura lista para subir el primer commit limpio a GitHub.
