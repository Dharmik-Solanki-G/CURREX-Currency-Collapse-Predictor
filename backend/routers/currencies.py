from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import Currency, RiskScore
from services.fx_service import get_bulk_usd_per_unit

router = APIRouter(prefix="/api", tags=["currencies"])

_ALIAS_CCY = {"VEF": "VES"}


def _spot_usd(r: RiskScore | None) -> float | None:
    if not r:
        return None
    v = r.current_rate_vs_usd
    if v is not None:
        fv = float(v)
        if fv > 0:
            return fv
    snap = r.signal_snapshot if isinstance(r.signal_snapshot, dict) else {}
    x = snap.get("current_rate_vs_usd")
    if x is not None:
        try:
            fx = float(x)
            if fx > 0:
                return fx
        except (TypeError, ValueError):
            pass
    return None


def _latest_risk_rows(db: Session) -> dict[str, RiskScore]:
    subq = (
        db.query(RiskScore.currency_code.label("cc"), func.max(RiskScore.scored_at).label("mx"))
        .group_by(RiskScore.currency_code)
        .subquery()
    )
    rows = (
        db.query(RiskScore)
        .join(subq, (RiskScore.currency_code == subq.c.cc) & (RiskScore.scored_at == subq.c.mx))
        .all()
    )
    return {r.currency_code: r for r in rows}


@router.get("/currencies")
def get_currencies(
    db: Session = Depends(get_db),
    enrich_spots: bool = Query(
        True,
        description="Fill RATE/USD from open.er-api when DB has no Yahoo spot (cached ~5 min)",
    ),
):
    by_code = _latest_risk_rows(db)
    all_currencies = db.query(Currency).all()
    rows = []
    for c in all_currencies:
        r = by_code.get(c.currency_code)
        rows.append(
            {
                "currency_code": c.currency_code,
                "currency_name": c.currency_name,
                "country_code": c.country_code,
                "country_name": c.country_name,
                "lat": c.lat,
                "lng": c.lng,
                "final_risk_score": float(r.final_risk_score if r else 0),
                "collapse_probability_48h": float(r.collapse_prob_48h if r else 0),
                "collapse_probability_7d": float(r.collapse_prob_7d if r else 0),
                "risk_tier": r.risk_tier if r else "LOW",
                "conflict_intensity_score": float(r.conflict_intensity_score if r else 0),
                "fx_stress_score": float(r.fx_stress_score if r else 0),
                "reserve_stress_score": float(r.reserve_stress_score if r else 0),
                "current_rate_vs_usd": _spot_usd(r),
                "composite_score": float(r.composite_score if r else 0),
                "analyst_narrative": r.analyst_narrative if r else "",
                "confidence": r.confidence if r else "LOW",
                "top_signals": r.top_signals if r else [],
                "scored_at": r.scored_at.isoformat() + "Z" if r and r.scored_at else None,
            }
        )

    if enrich_spots:
        bulk = get_bulk_usd_per_unit()
        for row in rows:
            existing = row["current_rate_vs_usd"]
            if existing is not None:
                try:
                    if float(existing) > 0:
                        continue
                except (TypeError, ValueError):
                    pass
            code = row["currency_code"].upper()
            iso = _ALIAS_CCY.get(code, code)
            spot = bulk.get(iso)
            if spot is not None and spot > 0:
                row["current_rate_vs_usd"] = round(float(spot), 8)

    return {"last_updated": datetime.now(timezone.utc), "currencies": rows}


@router.get("/top-risk")
def get_top_risk(db: Session = Depends(get_db)):
    by_code = _latest_risk_rows(db)
    latest = sorted(by_code.values(), key=lambda x: float(x.final_risk_score or 0), reverse=True)[:5]
    top = []
    for idx, r in enumerate(latest, start=1):
        c = db.query(Currency).filter(Currency.currency_code == r.currency_code).first()
        top.append(
            {
                "rank": idx,
                "currency_code": r.currency_code,
                "country": c.country_name if c else r.currency_code,
                "score": float(r.final_risk_score or 0),
                "tier": r.risk_tier or "LOW",
            }
        )
    return {"top_5": top}
