from datetime import date, datetime
from typing import Any

from pydantic import BaseModel


class CurrencyRisk(BaseModel):
    currency_code: str
    currency_name: str
    country_code: str
    country_name: str
    lat: float
    lng: float
    final_risk_score: float
    collapse_probability_48h: float
    collapse_probability_7d: float
    risk_tier: str
    conflict_intensity_score: float
    fx_stress_score: float
    reserve_stress_score: float
    analyst_narrative: str
    confidence: str


class CurrenciesResponse(BaseModel):
    last_updated: datetime
    currencies: list[CurrencyRisk]


class BacktestRow(BaseModel):
    date: date
    predicted_score: float
    predicted_48h_prob: float
    actual_crash: bool
    crash_magnitude: float | None = None
    crash_date: date | None = None


class BacktestResponse(BaseModel):
    currency_code: str
    backtest_data: list[BacktestRow]
    accuracy_metrics: dict[str, Any]
