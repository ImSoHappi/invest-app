# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo siguiendo el formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y versionado semántico ([SemVer](https://semver.org/)).

## [0.5.0] - 2026-12-16
### Added
- Suite de 9 tests de casos borde (`tests/test_optimizer.py`) cubriendo limpieza de filas vacías, nulos parciales, valores no numéricos, datos insuficientes, parámetros inválidos, infactibilidad de `max_weight` y `risk_level` (GMV), matriz de covarianza singular y cota activa de volatilidad.
- Pipeline de CI en GitHub Actions (`.github/workflows/ci.yml`) con **Ruff** y `pytest`, más `Makefile` con comandos rápidos (`test`, `lint`, `ci`, `run`, `docker-build`, `docker-run`).

## [0.4.0] - 2026-12-16
### Added
- Endpoint REST `POST /optimize-portfolio` (`multipart/form-data`) y `GET /health` en `app/main.py`, con documentación interactiva en Swagger UI (`/docs`).

## [0.3.0] - 2026-12-16
### Added
- Módulo `app/optimizer.py` con el motor matemático de Markowitz (*long-only*, Media-Varianza anualizada) y pre-check del portafolio de mínima varianza global (GMV).

## [0.2.0] - 2026-12-16
### Added
- Módulo `app/validation.py` con validación de parámetros (`risk_level`, `max_weight`), limpieza y validación estricta del CSV de retornos (`parse_returns_csv`) y pre-check de factibilidad de pesos (`validate_weight_feasibility`).

## [0.1.0] - 2026-12-16
### Added
- Documentación inicial de negocio (`documentacion/PRD.md`) y especificación técnica (`documentacion/TECH_SPEC.md`).
- Planificación incremental de tareas en `tareas/` bajo estructura OpenSpec.
- Configuración base del proyecto: `requirements.txt`, `Dockerfile`, `render.yaml`, `.gitignore` y estructura inicial de `app/` y `tests/`.
