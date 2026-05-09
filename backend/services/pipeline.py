import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.orm import Session

from models import Currency, RiskScore
from services.fx_service import fetch_fx_data
from services.gdelt_service import fetch_conflict_data
from services.imf_service import fetch_reserve_data
from services.nvidia_service import score_all_currencies
from services.signal_engine import compute_composite_score, get_tier_from_score


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _load_currencies() -> list[dict]:
    with open(DATA_DIR / "currencies.json", "r", encoding="utf-8") as f:
        return json.load(f)


async def refresh_all_currencies(db: Session) -> dict:
    currencies = db.query(Currency).all()
    if not currencies:
        for row in _load_currencies():
            db.add(
                Currency(
                    currency_code=row["code"],
                    currency_name=row["name"],
                    country_code=row["iso2"],
                    country_name=row["country"],
                    lat=row["lat"],
                    lng=row["lng"],
                    imf_country_code=row["iso2"],
                    yahoo_pair=row["yahoo"],
                )
            )
        db.commit()
        currencies = db.query(Currency).all()

    raw_payload = []
    for c in currencies:
        conflict = fetch_conflict_data(c.country_name, c.country_code)
        fx = fetch_fx_data(c.yahoo_pair or "", c.currency_code)
        reserve = fetch_reserve_data(c.country_code)
        composite = compute_composite_score(conflict["conflict_intensity_score"], fx["fx_stress_score"], reserve["reserve_stress_score"])
        raw_payload.append(
            {
                "currency_code": c.currency_code,
                "currency_name": c.currency_name,
                **conflict,
                **fx,
                **reserve,
                "composite_score": composite,
                "_snapshot": {
                    "top_headlines": conflict.get("top_headlines") or [],
                    "conflict_articles_7d": conflict.get("conflict_articles_7d"),
                    "avg_tone_7d": conflict.get("avg_tone_7d"),
                    "roc_30d": fx.get("roc_30d"),
                    "volume_spike": fx.get("volume_spike"),
                    "current_rate_vs_usd": fx.get("current_rate_vs_usd"),
                    "import_coverage_months": reserve.get("import_coverage_months"),
                },
            }
        )

    ai_scores = await score_all_currencies(raw_payload)
    db.execute(delete(RiskScore))
    for raw, ai in zip(raw_payload, ai_scores):
        final_score = float(ai.get("final_risk_score", raw["composite_score"]))
        db.add(
            RiskScore(
                currency_code=raw["currency_code"],
                scored_at=datetime.now(timezone.utc),
                conflict_intensity_score=raw["conflict_intensity_score"],
                fx_stress_score=raw["fx_stress_score"],
                reserve_stress_score=raw["reserve_stress_score"],
                composite_score=raw["composite_score"],
                final_risk_score=final_score,
                collapse_prob_48h=float(ai.get("collapse_probability_48h", final_score / 200)),
                collapse_prob_7d=float(ai.get("collapse_probability_7d", final_score / 120)),
                risk_tier=ai.get("risk_tier", get_tier_from_score(final_score)),
                confidence=ai.get("confidence", "LOW"),
                analyst_narrative=ai.get("analyst_narrative", "No narrative available."),
                top_signals=ai.get("top_signals", []),
                conflict_articles_48h=raw["conflict_articles_48h"],
                avg_tone_48h=raw["avg_tone_48h"],
                roc_7d=raw["roc_7d"],
                rsi_14=raw["rsi_14"],
                current_rate_vs_usd=raw.get("current_rate_vs_usd"),
                volatility_annualized=raw["volatility_annualized"],
                reserves_usd_bn=raw["reserves_usd_bn"],
                drawdown_6m_pct=raw["drawdown_6m_pct"],
                signal_snapshot=raw.get("_snapshot"),
            )
        )
    db.commit()
    return {"status": "ok", "count": len(raw_payload)}
