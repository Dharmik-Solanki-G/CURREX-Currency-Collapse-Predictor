from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from services.pipeline import refresh_all_currencies

router = APIRouter(prefix="/api", tags=["admin"])
LAST_REFRESH: datetime | None = None


@router.post("/refresh")
async def refresh(db: Session = Depends(get_db)):
    global LAST_REFRESH
    result = await refresh_all_currencies(db)
    LAST_REFRESH = datetime.now(timezone.utc)
    return {"status": "ok", "result": result, "last_refresh": LAST_REFRESH}


@router.get("/health")
def health():
    return {"status": "ok", "last_refresh": LAST_REFRESH}
