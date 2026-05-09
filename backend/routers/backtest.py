from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import BacktestHistory

router = APIRouter(prefix="/api/backtest", tags=["backtest"])


@router.get("/{currency_code}")
def get_backtest(currency_code: str, start: date | None = None, end: date | None = None, db: Session = Depends(get_db)):
    currency_code = currency_code.upper()
    query = db.query(BacktestHistory).filter(BacktestHistory.currency_code == currency_code)
    if start:
        query = query.filter(BacktestHistory.date >= start)
    if end:
        query = query.filter(BacktestHistory.date <= end)
    rows = query.order_by(BacktestHistory.date.asc()).all()
    positives = len([r for r in rows if r.actual_crash and r.predicted_score >= 80])
    false_pos = len([r for r in rows if not r.actual_crash and r.predicted_score >= 80])
    all_crash = len([r for r in rows if r.actual_crash]) or 1
    metrics = {
        "true_positives": positives,
        "false_positives": false_pos,
        "precision": round(positives / max(positives + false_pos, 1), 2),
        "recall": round(positives / all_crash, 2),
    }
    return {
        "currency_code": currency_code,
        "backtest_data": [
            {
                "date": r.date.isoformat(),
                "predicted_score": r.predicted_score,
                "predicted_48h_prob": r.predicted_48h_prob,
                "actual_crash": r.actual_crash,
                "actual_change_pct": r.crash_magnitude or 0,
                "crash_magnitude": r.crash_magnitude,
                "crash_date": r.crash_date.isoformat() if r.crash_date else None,
            }
            for r in rows
        ],
        "accuracy_metrics": metrics,
    }
