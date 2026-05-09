from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker

from config import settings


connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def ensure_sqlite_columns() -> None:
    if not settings.database_url.startswith("sqlite"):
        return
    try:
        insp = inspect(engine)
        if not insp.has_table("risk_scores"):
            return
        cols = {c["name"] for c in insp.get_columns("risk_scores")}
        if "signal_snapshot" not in cols:
            with engine.connect() as conn:
                conn.execute(text("ALTER TABLE risk_scores ADD COLUMN signal_snapshot TEXT"))
                conn.commit()
        cols = {c["name"] for c in insp.get_columns("risk_scores")}
        if "current_rate_vs_usd" not in cols:
            with engine.connect() as conn:
                conn.execute(text("ALTER TABLE risk_scores ADD COLUMN current_rate_vs_usd FLOAT"))
                conn.commit()
    except Exception:
        pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
