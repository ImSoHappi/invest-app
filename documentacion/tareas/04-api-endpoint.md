# 04 — Endpoint REST FastAPI (`app/main.py`)

## Problem Statement & Goals
Exponer el servicio como API REST cumpliendo exactamente el contrato de entrada/salida definido en la prueba (`POST /optimize-portfolio` con `multipart/form-data`) y un endpoint de salud para Render (`GET /health`).

## Non-Goals & Constraints
* No contener lógica matemática ni de parseo de CSV dentro de `main.py` (delegar a `validation.py` y `optimizer.py`).
* No retornar errores `500` por entradas inválidas o problemas infactibles.

## API Contracts
* `GET /health` → `200 OK`: `{"status": "ok"}` (para health checks de Render).
* `POST /optimize-portfolio` (`multipart/form-data`):
  * `file: UploadFile`
  * `risk_level: float = Form(...)`
  * `max_weight: float = Form(...)`
  * Respuesta exitosa `200 OK`:
    ```json
    {
      "optimal_portfolio": {
        "ticker_1": 0.15,
        "ticker_2": 0.10
      }
    }
    ```
  * Error de validación o infactibilidad (`ValueError`) → `422 Unprocessable Entity` con `{"detail": "<mensaje claro>"}`.

## Acceptance Criteria & Test Strategy
* `curl -X POST http://localhost:8000/optimize-portfolio -F "file=@returns.csv" -F "risk_level=1.0" -F "max_weight=0.15"` responde `200 OK` con el JSON esperado.
* Peticiones con parámetros inválidos o CSV erróneo devuelven `422` con mensaje legible.
