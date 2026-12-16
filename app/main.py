from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.optimizer import optimize_markowitz
from app.validation import (
    parse_returns_csv,
    validate_parameters,
    validate_weight_feasibility,
)

app = FastAPI(
    title="Portfolio Optimization API",
    description=(
        "REST API for long-only Markowitz (Mean-Variance) portfolio optimization "
        "from daily asset returns."
    ),
    version="0.5.0",
)


class OptimizePortfolioResponse(BaseModel):
    optimal_portfolio: dict[str, float]


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Health check endpoint for Render and container orchestration."""
    return {"status": "ok"}


@app.post(
    "/optimize-portfolio",
    response_model=OptimizePortfolioResponse,
    tags=["Optimization"],
    summary="Optimize portfolio weights",
)
async def optimize_portfolio(
    file: Annotated[
        UploadFile,
        File(description="CSV file with daily returns in date/ticker format."),
    ],
    risk_level: Annotated[
        float,
        Form(
            description="Maximum allowed annualized portfolio volatility (e.g., 1.0 = 100%)."
        ),
    ],
    max_weight: Annotated[
        float,
        Form(
            description="Maximum allowed weight per asset in (0, 1] (e.g., 0.15 = 15%)."
        ),
    ],
) -> OptimizePortfolioResponse:
    """Compute optimal long-only portfolio weights maximizing expected return."""
    try:
        validate_parameters(risk_level=risk_level, max_weight=max_weight)
        file_bytes = await file.read()
        returns = parse_returns_csv(file_bytes)
        validate_weight_feasibility(
            num_assets=returns.shape[1], max_weight=max_weight
        )
        weights = optimize_markowitz(
            returns=returns, risk_level=risk_level, max_weight=max_weight
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return OptimizePortfolioResponse(optimal_portfolio=weights)
