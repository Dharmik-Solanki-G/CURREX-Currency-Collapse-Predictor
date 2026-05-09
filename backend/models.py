from datetime import datetime, date
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, JSON, String, Text, Index
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Currency(Base):
    __tablename__ = "currencies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    currency_code: Mapped[str] = mapped_column(String(3), unique=True, index=True)
    currency_name: Mapped[str] = mapped_column(String(100))
    country_code: Mapped[str] = mapped_column(String(2))
    country_name: Mapped[str] = mapped_column(String(100))
    lat: Mapped[float] = mapped_column(Float)
    lng: Mapped[float] = mapped_column(Float)
    imf_country_code: Mapped[str | None] = mapped_column(String(10), nullable=True)
    yahoo_pair: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class RiskScore(Base):
    __tablename__ = "risk_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    currency_code: Mapped[str] = mapped_column(String(3), ForeignKey("currencies.currency_code"), index=True)
    scored_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    conflict_intensity_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    fx_stress_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    reserve_stress_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    composite_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    final_risk_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    collapse_prob_48h: Mapped[float | None] = mapped_column(Float, nullable=True)
    collapse_prob_7d: Mapped[float | None] = mapped_column(Float, nullable=True)
    risk_tier: Mapped[str | None] = mapped_column(String(20), nullable=True)
    confidence: Mapped[str | None] = mapped_column(String(10), nullable=True)
    analyst_narrative: Mapped[str | None] = mapped_column(Text, nullable=True)
    top_signals: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    conflict_articles_48h: Mapped[int | None] = mapped_column(Integer, nullable=True)
    avg_tone_48h: Mapped[float | None] = mapped_column(Float, nullable=True)
    roc_7d: Mapped[float | None] = mapped_column(Float, nullable=True)
    rsi_14: Mapped[float | None] = mapped_column(Float, nullable=True)
    current_rate_vs_usd: Mapped[float | None] = mapped_column(Float, nullable=True)
    volatility_annualized: Mapped[float | None] = mapped_column(Float, nullable=True)
    reserves_usd_bn: Mapped[float | None] = mapped_column(Float, nullable=True)
    drawdown_6m_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Raw snapshot for UI transparency (headlines, FX extras, reserve coverage)
    signal_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class BacktestHistory(Base):
    __tablename__ = "backtest_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    currency_code: Mapped[str] = mapped_column(String(3), ForeignKey("currencies.currency_code"), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    predicted_score: Mapped[float] = mapped_column(Float)
    predicted_48h_prob: Mapped[float] = mapped_column(Float)
    actual_crash: Mapped[bool] = mapped_column(Boolean, default=False)
    crash_magnitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    crash_date: Mapped[date | None] = mapped_column(Date, nullable=True)


Index("idx_risk_scores_currency", RiskScore.currency_code, RiskScore.scored_at.desc())
Index("idx_backtest_currency", BacktestHistory.currency_code, BacktestHistory.date)
