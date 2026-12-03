import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.user import Scan, User
from app.core.security import get_current_user
from app.schemas.scan import TrendPoint

router = APIRouter(prefix="/trends", tags=["Trends"])

@router.get("", response_model=list[TrendPoint])
async def get_trends(
    days: int = Query(30, ge=1, le=90),
    tz_offset_minutes: int = Query(0, ge=-840, le=840, description="JavaScript Date.getTimezoneOffset() of the caller"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Daily risk counts for the caller's own scans, one point per day, oldest first.

    Previously this mixed every user's scans (capped at the latest 100, so counts were wrong past that)
    and returned an invented sample series when fewer than 5 scans existed.
    """
    shift = datetime.timedelta(minutes=tz_offset_minutes)
    today = (datetime.datetime.utcnow() - shift).date()
    first_day = today - datetime.timedelta(days=days - 1)
    since_utc = datetime.datetime.combine(first_day, datetime.time()) + shift

    points = {first_day + datetime.timedelta(days=i): {"low": 0, "medium": 0, "high": 0, "total": 0} for i in range(days)}
    rows = (await db.execute(
        select(Scan.created_at, Scan.risk_tier).where(Scan.user_id == current_user.id, Scan.created_at >= since_utc)
    )).all()
    for created_at, tier in rows:
        counts = points.get((created_at - shift).date())
        if counts is None:
            continue
        t = (tier or "").lower()
        counts["high" if t in ("high", "critical") else "medium" if t == "medium" else "low"] += 1
        counts["total"] += 1

    return [TrendPoint(date=day.strftime("%b %d"), **counts) for day, counts in points.items()]
