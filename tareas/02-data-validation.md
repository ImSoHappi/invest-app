# 02 — Limpieza de CSV y Validaciones de Entrada (`app/validation.py`)

## Problem Statement & Goals
Blindar la entrada del servicio antes de tocar el optimizador matemático, garantizando que parámetros inválidos, archivos corruptos, filas vacías (como `2023-05-15` en el dataset de referencia) o restricciones imposibles se detecten temprano con mensajes claros.

## Non-Goals & Constraints
* No incluye lógica de optimización ni matrices de covarianza (`optimizer.py`).
* Funciones cortas, cohesivas y sin sobre-fragmentación en utilitarios innecesarios.
* Ante cualquier error de entrada o precondición, lanzar `ValueError` con un mensaje descriptivo para que la API responda `422`.

## Technical Architecture & Data Models
Módulo `app/validation.py` con funciones simples:
1. `validate_parameters(risk_level: float, max_weight: float) -> None`
   * Verifica `risk_level > 0` y `0 < max_weight <= 1.0` (y que no sean `NaN`/`inf`).
2. `parse_returns_csv(file_bytes: bytes) -> pd.DataFrame`
   * Decodifica UTF-8 (error si el archivo está vacío o no es texto válido).
   * Lee CSV con `index_col=0` (soporta primera columna de fechas sin header).
   * Elimina filas completamente vacías (`dropna(how="all")`).
   * Convierte todas las columnas de activos a numérico (`pd.to_numeric(..., errors="raise")`).
   * Verifica: mínimo 2 activos (columnas), mínimo 2 filas válidas, cero `NaN` o `inf` restantes.
3. `validate_weight_feasibility(num_assets: int, max_weight: float) -> None`
   * Verifica `num_assets * max_weight >= 1.0 - 1e-9`; si no, informa el `max_weight` mínimo requerido (`1 / num_assets`).

## Acceptance Criteria & Test Strategy
* Acepta correctamente el CSV real de la prueba (`returns.csv` con su fila inicial vacía) devolviendo un `DataFrame` limpio de `(501, 12)`.
* Rechaza con `ValueError` claro: CSV vacío, < 2 activos, < 2 días válidos, `NaN` parciales, texto en celdas numéricas, `risk_level <= 0`, `max_weight <= 0` o `> 1`, y `N * max_weight < 1`.
