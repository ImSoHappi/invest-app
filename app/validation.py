import io
import math

import numpy as np
import pandas as pd


def validate_parameters(risk_level: float, max_weight: float) -> None:
    """Validate that risk_level and max_weight are finite and within valid bounds."""
    if not math.isfinite(risk_level) or risk_level <= 0:
        raise ValueError("risk_level must be a finite number greater than 0.")
    if not math.isfinite(max_weight) or max_weight <= 0 or max_weight > 1.0:
        raise ValueError("max_weight must be a finite number in the range (0, 1].")


def parse_returns_csv(file_bytes: bytes) -> pd.DataFrame:
    """Parse, clean, and validate a daily returns CSV in date/ticker format."""
    if not file_bytes or not file_bytes.strip():
        raise ValueError("The uploaded CSV file is empty.")

    try:
        text = file_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("CSV file must be UTF-8 encoded.") from exc

    try:
        df = pd.read_csv(io.StringIO(text), index_col=0)
    except Exception as exc:
        raise ValueError(f"Could not parse CSV file: {exc}") from exc

    # Drop completely empty rows (e.g., initial date row after pct_change)
    df = df.dropna(how="all")

    if df.shape[1] < 2:
        raise ValueError("CSV must contain at least 2 asset columns.")
    if df.shape[0] < 2:
        raise ValueError("CSV must contain at least 2 valid return rows.")

    # Strip whitespace from ticker names and check for duplicates/empty headers
    df.columns = [str(col).strip() for col in df.columns]
    if any(not col for col in df.columns):
        raise ValueError("All asset columns must have non-empty ticker names.")
    if len(set(df.columns)) != len(df.columns):
        raise ValueError("CSV contains duplicate ticker columns.")

    # Convert all asset columns to numeric
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col], errors="raise")
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"Column '{col}' contains non-numeric values."
            ) from exc

    if df.isna().any().any():
        raise ValueError(
            "CSV contains missing values (NaN) in partially filled rows."
        )
    if not np.isfinite(df.to_numpy()).all():
        raise ValueError("CSV contains infinite values (inf / -inf).")

    return df


def validate_weight_feasibility(num_assets: int, max_weight: float) -> None:
    """Verify that weights can sum to 1.0 given the per-asset max_weight cap."""
    if num_assets * max_weight < 1.0 - 1e-9:
        min_required = round(1.0 / num_assets, 6)
        raise ValueError(
            f"Infeasible constraints: {num_assets} assets with max_weight={max_weight} "
            f"can sum at most {num_assets * max_weight:.4f} (< 1.0). "
            f"Minimum max_weight required is {min_required}."
        )
