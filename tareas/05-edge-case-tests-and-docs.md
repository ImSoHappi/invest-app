# 05 — Tests de Casos Borde, Verificación y Documentación Final

## Problem Statement & Goals
Blindar el cálculo y las validaciones mediante una suite acotada de tests sobre casos borde, verificar el funcionamiento end-to-end con el CSV real y completar el `README.md` con la explicación del modelo (Pregunta 1) y la arquitectura de producción (Pregunta 2).

## Non-Goals & Constraints
* No escribir tests triviales o redundantes; enfocar `tests/test_optimizer.py` en blindar los casos borde del cálculo y validación.
* Mantener el `README.md` claro, conciso y listo para evaluación técnica.

## Test Strategy (`tests/test_optimizer.py`)
Casos borde mínimos obligatorios a cubrir:
1. **Dataset real (`returns.csv`)**: `risk_level=1.0, max_weight=0.15` → pesos en `[0, 0.15]`, suma `1.0`, volatilidad $\le 1.0$.
2. **Fila inicial 100% vacía**: se limpia sin error; **nulos parciales**: lanza error `422`.
3. **Infactibilidad por `max_weight`**: 4 activos con `max_weight=0.20` (`4 * 0.20 < 1.0`) → `422`.
4. **Infactibilidad por `risk_level`**: `risk_level` menor a la volatilidad GMV → `422` indicando volatilidad mínima.
5. **Parámetros fuera de rango**: `risk_level <= 0`, `max_weight <= 0`, `max_weight > 1`.
6. **Datos insuficientes o inválidos**: < 2 activos, < 2 filas válidas, texto no numérico.
7. **Caso degenerado numérico**: dos activos idénticos (matriz de covarianza singular) → resuelve sin `NaN`.

## Acceptance Criteria
* `pytest` pasa al 100% sin warnings críticos ni tests omitidos.
* `README.md` completo (justificación Markowitz, instrucciones locales/Docker, ejemplo `curl`, URL de despliegue y arquitectura Pregunta 2).
* Repositorio listo para push a GitHub y despliegue en Render.
