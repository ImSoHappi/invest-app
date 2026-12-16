import math

import numpy as np
from fastapi.testclient import TestClient

from app.main import app
from app.optimizer import TRADING_DAYS
from app.validation import parse_returns_csv

client = TestClient(app)


def _post_optimize(csv_content: str, risk_level: str, max_weight: str):
    return client.post(
        "/optimize-portfolio",
        files={"file": ("returns.csv", csv_content.encode("utf-8"), "text/csv")},
        data={"risk_level": risk_level, "max_weight": max_weight},
    )


def test_initial_empty_row_is_cleaned_and_optimized():
    csv_data = (
        ",AAA,BBB,CCC\n"
        "2024-01-01,,,\n"
        "2024-01-02,0.01,0.005,-0.002\n"
        "2024-01-03,-0.004,0.012,0.003\n"
        "2024-01-04,0.008,-0.003,0.001\n"
        "2024-01-05,0.002,0.007,0.004\n"
    )
    res = _post_optimize(csv_data, risk_level="1.0", max_weight="0.5")
    assert res.status_code == 200, res.text
    weights = res.json()["optimal_portfolio"]
    assert set(weights.keys()) == {"AAA", "BBB", "CCC"}
    assert math.isclose(sum(weights.values()), 1.0, abs_tol=1e-6)
    assert all(0.0 <= w <= 0.5 + 1e-8 for w in weights.values())


def test_partial_nan_rejected():
    csv_data = (
        ",AAA,BBB\n"
        "2024-01-02,0.01,\n"
        "2024-01-03,0.02,0.01\n"
    )
    res = _post_optimize(csv_data, risk_level="1.0", max_weight="0.6")
    assert res.status_code == 422
    assert "missing values" in res.json()["detail"].lower()


def test_non_numeric_values_rejected():
    csv_data = (
        ",AAA,BBB\n"
        "2024-01-02,0.01,bad_value\n"
        "2024-01-03,0.02,0.01\n"
    )
    res = _post_optimize(csv_data, risk_level="1.0", max_weight="0.6")
    assert res.status_code == 422
    assert "non-numeric" in res.json()["detail"].lower()


def test_insufficient_assets_and_rows_rejected():
    one_asset = ",AAA\n2024-01-02,0.01\n2024-01-03,0.02\n"
    res1 = _post_optimize(one_asset, risk_level="1.0", max_weight="1.0")
    assert res1.status_code == 422
    assert "at least 2 asset" in res1.json()["detail"].lower()

    one_row = ",AAA,BBB\n2024-01-02,0.01,0.02\n"
    res2 = _post_optimize(one_row, risk_level="1.0", max_weight="0.6")
    assert res2.status_code == 422
    assert "at least 2 valid return rows" in res2.json()["detail"].lower()


def test_parameter_bounds_rejected():
    csv_data = ",AAA,BBB\n2024-01-02,0.01,0.02\n2024-01-03,-0.01,0.01\n"

    assert _post_optimize(csv_data, risk_level="0", max_weight="0.6").status_code == 422
    assert _post_optimize(csv_data, risk_level="-0.5", max_weight="0.6").status_code == 422
    assert _post_optimize(csv_data, risk_level="1.0", max_weight="0").status_code == 422
    assert _post_optimize(csv_data, risk_level="1.0", max_weight="1.2").status_code == 422


def test_infeasible_max_weight_rejected():
    # 4 assets with max_weight=0.20 can sum at most 0.80 < 1.0
    csv_data = (
        ",A,B,C,D\n"
        "2024-01-02,0.01,0.02,0.01,-0.01\n"
        "2024-01-03,-0.01,0.01,0.02,0.01\n"
    )
    res = _post_optimize(csv_data, risk_level="1.0", max_weight="0.20")
    assert res.status_code == 422
    assert "infeasible constraints" in res.json()["detail"].lower()


def test_infeasible_risk_level_below_gmv_rejected():
    csv_data = (
        ",AAA,BBB,CCC\n"
        "2024-01-02,0.02,-0.01,0.015\n"
        "2024-01-03,-0.015,0.02,-0.01\n"
        "2024-01-04,0.01,0.015,-0.02\n"
        "2024-01-05,0.025,-0.02,0.01\n"
    )
    res = _post_optimize(csv_data, risk_level="0.001", max_weight="0.6")
    assert res.status_code == 422
    assert "minimum achievable annualized volatility" in res.json()["detail"].lower()


def test_identical_assets_singular_covariance_resolves_without_nan():
    csv_data = (
        ",AAA,BBB,CCC\n"
        "2024-01-02,0.01,0.01,0.002\n"
        "2024-01-03,-0.005,-0.005,0.004\n"
        "2024-01-04,0.015,0.015,-0.001\n"
        "2024-01-05,0.003,0.003,0.006\n"
    )
    res = _post_optimize(csv_data, risk_level="1.0", max_weight="0.5")
    assert res.status_code == 200, res.text
    weights = res.json()["optimal_portfolio"]
    assert all(math.isfinite(w) for w in weights.values())
    assert math.isclose(sum(weights.values()), 1.0, abs_tol=1e-6)


def test_active_volatility_constraint_is_respected():
    csv_data = (
        ",LOW,MED,HIGH\n"
        "2024-01-02,0.001,0.010,0.030\n"
        "2024-01-03,0.002,-0.008,-0.025\n"
        "2024-01-04,0.001,0.012,0.035\n"
        "2024-01-05,0.002,-0.005,-0.015\n"
        "2024-01-06,0.001,0.009,0.020\n"
    )
    target_risk = 0.15
    res = _post_optimize(csv_data, risk_level=str(target_risk), max_weight="0.8")
    assert res.status_code == 200, res.text

    weights_dict = res.json()["optimal_portfolio"]
    df = parse_returns_csv(csv_data.encode("utf-8"))
    cov = df.cov().to_numpy(dtype=float) * TRADING_DAYS
    w = np.array([weights_dict[col] for col in df.columns])
    realized_vol = float(np.sqrt(w @ cov @ w))
    assert realized_vol <= target_risk + 1e-6
