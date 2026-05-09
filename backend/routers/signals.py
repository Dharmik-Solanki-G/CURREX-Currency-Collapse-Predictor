from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from database import get_db
from models import RiskScore

router = APIRouter(prefix="/api/signals", tags=["signals"])


@router.get("/{currency_code}")
def get_signal(currency_code: str, db: Session = Depends(get_db)):
    currency_code = currency_code.upper()
    current = (
        db.query(RiskScore).filter(RiskScore.currency_code == currency_code).order_by(desc(RiskScore.scored_at)).first()
    )
    if not current:
        raise HTTPException(status_code=404, detail="Currency not found")
    snap = current.signal_snapshot if isinstance(current.signal_snapshot, dict) else {}
    history = (
        db.query(RiskScore)
        .filter(RiskScore.currency_code == currency_code, RiskScore.scored_at >= current.scored_at - timedelta(days=30))
        .order_by(RiskScore.scored_at.asc())
        .all()
    )
    cov = snap.get("import_coverage_months")
    if cov is None:
        cov = 4.0
    return {
        "currency_code": currency_code,
        "scored_at": current.scored_at.isoformat() + "Z" if current.scored_at else None,
        "final_risk_score": float(current.final_risk_score or 0),
        "composite_score": float(current.composite_score or 0),
        "collapse_probability_48h": float(current.collapse_prob_48h or 0),
        "collapse_probability_7d": float(current.collapse_prob_7d or 0),
        "risk_tier": current.risk_tier,
        "confidence": current.confidence,
        "signal_breakdown": {
            "conflict": {
                "score": current.conflict_intensity_score,
                "articles_48h": current.conflict_articles_48h,
                "articles_7d": snap.get("conflict_articles_7d"),
                "avg_tone_48h": current.avg_tone_48h,
                "avg_tone_7d": snap.get("avg_tone_7d"),
                "top_headlines": snap.get("top_headlines") or [],
            },
            "fx": {
                "score": current.fx_stress_score,
                "roc_7d": current.roc_7d,
                "roc_30d": snap.get("roc_30d"),
                "rsi": current.rsi_14,
                "volatility": current.volatility_annualized,
                "current_rate_vs_usd": current.current_rate_vs_usd
                if current.current_rate_vs_usd is not None
                else snap.get("current_rate_vs_usd"),
                "volume_spike": snap.get("volume_spike"),
            },
            "reserve": {
                "score": current.reserve_stress_score,
                "reserves_usd_bn": current.reserves_usd_bn,
                "drawdown_pct": current.drawdown_6m_pct,
                "coverage_months": cov,
            },
        },
        "top_signals": current.top_signals or [],
        "analyst_narrative": current.analyst_narrative,
        "historical_scores_30d": [{"date": row.scored_at.date().isoformat(), "score": row.final_risk_score} for row in history],
    }
