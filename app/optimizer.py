import numpy as np
import pandas as pd
from scipy.optimize import minimize

TRADING_DAYS = 252


def _solve_min_variance(
    cov: np.ndarray, max_weight: float
) -> tuple[np.ndarray, float]:
    """Compute the Global Minimum Variance (GMV) portfolio and its volatility."""
    n = cov.shape[0]
    x0 = np.full(n, 1.0 / n)
    bounds = [(0.0, max_weight)] * n
    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]

    # Minimize variance (w^T cov w) instead of volatility to keep gradient smooth at 0
    result = minimize(
        fun=lambda w: float(w @ cov @ w),
        x0=x0,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 500},
    )

    if not result.success or not np.isfinite(result.x).all():
        raise ValueError(
            f"Could not compute minimum variance portfolio: {result.message}"
        )

    weights = np.clip(result.x, 0.0, max_weight)
    gmv_vol = float(np.sqrt(max(0.0, float(weights @ cov @ weights))))
    return weights, gmv_vol


def optimize_markowitz(
    returns: pd.DataFrame, risk_level: float, max_weight: float
) -> dict[str, float]:
    """Maximize annualized expected return subject to annualized volatility <= risk_level."""
    mu = returns.mean().to_numpy(dtype=float) * TRADING_DAYS
    cov = returns.cov().to_numpy(dtype=float) * TRADING_DAYS
    n = len(mu)

    gmv_weights, gmv_vol = _solve_min_variance(cov, max_weight)
    if risk_level < gmv_vol - 1e-9:
        raise ValueError(
            f"Infeasible risk_level={risk_level}: minimum achievable annualized "
            f"volatility for this universe and max_weight={max_weight} is {gmv_vol:.6f}."
        )

    bounds = [(0.0, max_weight)] * n
    constraints = [
        {"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
        {"type": "ineq", "fun": lambda w: (risk_level**2) - float(w @ cov @ w)},
    ]

    result = minimize(
        fun=lambda w: -float(mu @ w),
        x0=gmv_weights,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-12, "maxiter": 500},
    )

    if not result.success or not np.isfinite(result.x).all():
        raise ValueError(f"Optimization failed to converge: {result.message}")

    weights = np.clip(result.x, 0.0, max_weight)
    weights[weights < 1e-8] = 0.0
    total = float(weights.sum())
    if total <= 0:
        raise ValueError("Optimization produced zero total weight.")
    weights = weights / total

    return {ticker: float(w) for ticker, w in zip(returns.columns, weights)}
