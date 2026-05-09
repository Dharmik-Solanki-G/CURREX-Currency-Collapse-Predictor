import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "backend"))

from database import Base
from models import BacktestHistory, Currency  # noqa: E402


def main():
    engine = create_engine("sqlite:///./currex.db", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    data_dir = ROOT / "backend" / "data"
    currencies = json.loads((data_dir / "currencies.json").read_text(encoding="utf-8"))
    backtest = json.loads((data_dir / "backtest_rub_2022.json").read_text(encoding="utf-8"))
    with Session(engine) as db:
        for c in currencies:
            if not db.query(Currency).filter(Currency.currency_code == c["code"]).first():
                db.add(
                    Currency(
                        currency_code=c["code"],
                        currency_name=c["name"],
                        country_code=c["iso2"],
                        country_name=c["country"],
                        lat=c["lat"],
                        lng=c["lng"],
                        imf_country_code=c["iso2"],
                        yahoo_pair=c["yahoo"],
                    )
                )
        db.commit()
        for b in backtest:
            exists = db.query(BacktestHistory).filter(
                BacktestHistory.currency_code == "RUB", BacktestHistory.date == datetime.fromisoformat(b["date"]).date()
            ).first()
            if exists:
                continue
            db.add(
                BacktestHistory(
                    currency_code="RUB",
                    date=datetime.fromisoformat(b["date"]).date(),
                    predicted_score=b["predicted_score"],
                    predicted_48h_prob=b["predicted_48h_prob"],
                    actual_crash=b["actual_crash"],
                    crash_magnitude=b.get("crash_magnitude"),
                    crash_date=datetime.fromisoformat(b["crash_date"]).date() if b.get("crash_date") else None,
                )
            )
        db.commit()
    print("Seed complete")


if __name__ == "__main__":
    main()
