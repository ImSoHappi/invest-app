# 03 — Motor Matemático de Markowitz (`app/optimizer.py`)

## Problem Statement & Goals
Implementar el cálculo clásico de Markowitz (*long-only*, Media-Varianza) de forma limpia, determinista y explicable, incluyendo la verificación previa del Portafolio de Mínima Varianza Global (GMV) para detectar si el `risk_level` pedido es matemáticamente inalcanzable.

## Non-Goals & Constraints
* Sin modelos adicionales (sin Black-Litterman, sin shrinkage, sin regularización L2 extra).
* Sin lectura de archivos ni dependencias HTTP (recibe un `pd.DataFrame` limpio).
* Funciones pequeñas y fáciles de leer y explicar.

## Technical Architecture & Data Models
Módulo `app/optimizer.py`:
1. Cálculo de estadísticas anualizadas (`TRADING_DAYS = 252`):
   * `mu = returns.mean().to_numpy() * 252`
   * `cov = returns.cov().to_numpy() * 252`
2. `_solve_min_variance(cov, max_weight) -> tuple[np.ndarray, float]`:
   * Minimiza $\sqrt{w^T \Sigma w}$ sujeto a $\sum w_i = 1$ y $0 \le w_i \le \text{max\_weight}$ usando `scipy.optimize.minimize(..., method="SLSQP")`.
   * Si `risk_level < gmv_vol - 1e-9`, lanza `ValueError` indicando cuál es la volatilidad mínima alcanzable.
3. `optimize_markowitz(returns: pd.DataFrame, risk_level: float, max_weight: float) -> dict[str, float]`:
   * Usa los pesos del GMV como punto inicial factible `x0`.
   * Maximiza $\mu^T w$ (minimizando $-\mu^T w$) sujeto a:
     * $\sum w_i = 1.0$
     * $\text{risk\_level}^2 - w^T \Sigma w \ge 0$ (forma cuadrática suave para `SLSQP`)
     * $0 \le w_i \le \text{max\_weight}$
   * Verifica `result.success` y ausencia de `NaN`; limpia ruido numérico (`< 1e-8` → `0.0`) y normaliza para asegurar suma `1.0`.
   * Retorna `{ticker: float(weight)}` respetando los tickers originales.

## Acceptance Criteria & Test Strategy
* Con `returns.csv`, `risk_level=1.0`, `max_weight=0.15`, converge con pesos en `[0, 0.15]` y suma `1.0` (±1e-6).
* Con `risk_level` menor a la volatilidad GMV, lanza `ValueError` con el valor mínimo alcanzable.
* Maneja activos idénticos o volatilidad cero sin devolver `NaN`.
