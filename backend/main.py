from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import Base, SessionLocal, engine, ensure_sqlite_columns
from routers.admin import router as admin_router
from routers.backtest import router as backtest_router
from routers.currencies import router as currencies_router
from routers.signals import router as signals_router
from services.pipeline import refresh_all_currencies


scheduler = AsyncIOScheduler()


async def _scheduled_refresh():
    db = SessionLocal()
    try:
        await refresh_all_currencies(db)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_sqlite_columns()
    scheduler.add_job(_scheduled_refresh, "interval", minutes=settings.api_refresh_interval_minutes)
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title="CURREX API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(currencies_router)
app.include_router(signals_router)
app.include_router(backtest_router)
app.include_router(admin_router)
