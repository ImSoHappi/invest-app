# 05 — Tests de Casos Borde, Verificación y Documentación Final

## Problem Statement & Goals
Blindar el cálculo y las validaciones mediante una suite acotada de tests sobre casos borde, verificar el funcionamiento end-to-end con el CSV real.

## Non-Goals & Constraints
* No escribir tests triviales o redundantes; enfocar `tests/test_optimizer.py` en blindar los casos borde del cálculo y validación.

## Test Strategy (`tests/test_optimizer.py`)
9 tests acotados a casos borde de cálculo y validación:
1. **Limpieza de fila inicial vacía + optimización**: descarta la fila inicial vacía y optimiza con pesos en `[0, max_weight]` y suma `1.0`.
2. **Nulos parciales**: lanza error `422`.
3. **Valores no numéricos**: lanza error `422`.
4. **Datos insuficientes**: < 2 activos o < 2 filas válidas → `422`.
5. **Parámetros fuera de rango**: `risk_level <= 0`, `max_weight <= 0`, `max_weight > 1` → `422`.
6. **Infactibilidad por `max_weight`**: 4 activos con `max_weight=0.20` (`4 * 0.20 < 1.0`) → `422`.
7. **Infactibilidad por `risk_level`**: `risk_level` menor a la volatilidad GMV → `422` indicando volatilidad mínima.
8. **Caso degenerado numérico**: dos activos idénticos (matriz de covarianza singular) → resuelve sin `NaN` y suma `1.0`.
9. **Cota activa de volatilidad**: verifica que la volatilidad anualizada realizada del portafolio sea $\le \text{risk\_level}$.

## Acceptance Criteria
* `pytest` pasa al 100% sin warnings críticos ni tests omitidos.
* `README.md` completo
* Repositorio listo para push a GitHub y despliegue en Render.
