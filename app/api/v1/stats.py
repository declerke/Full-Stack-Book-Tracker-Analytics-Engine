from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, extract
from datetime import datetime, timedelta
from typing import Dict, Any, List
from app.core.database import get_db
from app.models.user import User
from app.models.book import Book, ReadingStatus
from app.models.quote import Quote
from app.api.v1.auth import get_current_user

router = APIRouter()

@router.get("/summary")
async def get_reading_summary(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    result = await db.execute(select(Book.status, func.count(Book.id)).where(Book.owner_id == current_user.id).group_by(Book.status))
    status_counts = dict(result.all())
    result = await db.execute(select(func.avg(Book.rating)).where(and_(Book.owner_id == current_user.id, Book.rating.isnot(None))))
    avg_rating = result.scalar() or 0
    result = await db.execute(select(func.count(Quote.id)).join(Book).where(Book.owner_id == current_user.id))
    total_quotes = result.scalar() or 0
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    result = await db.execute(
        select(func.count(func.distinct(func.date(Book.finished_reading))))
        .where(and_(Book.owner_id == current_user.id, Book.finished_reading >= thirty_days_ago))
    )
    reading_streak = result.scalar() or 0
    return {
        "total_books": sum(status_counts.values()),
        "books_finished": status_counts.get(ReadingStatus.FINISHED, 0),
        "books_reading": status_counts.get(ReadingStatus.CURRENTLY_READING, 0),
        "books_want_to_read": status_counts.get(ReadingStatus.WANT_TO_READ, 0),
        "average_rating": round(float(avg_rating), 2),
        "total_quotes": total_quotes,
        "reading_streak_days": reading_streak
    }

@router.get("/monthly-trends")
async def get_monthly_trends(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> List[Dict[str, Any]]:
    result = await db.execute(
        select(
            extract('year', Book.finished_reading).label('year'),
            extract('month', Book.finished_reading).label('month'),
            func.count(Book.id).label('count')
        )
        .where(and_(Book.owner_id == current_user.id, Book.status == ReadingStatus.FINISHED, Book.finished_reading.isnot(None)))
        .group_by('year', 'month').order_by('year', 'month')
    )
    return [{"year": int(row.year), "month": int(row.month), "books_finished": row.count} for row in result]

@router.get("/genre-distribution")
async def get_genre_distribution(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)) -> List[Dict[str, Any]]:
    result = await db.execute(
        select(Book.genre, func.count(Book.id))
        .where(and_(Book.owner_id == current_user.id, Book.genre.isnot(None)))
        .group_by(Book.genre).order_by(func.count(Book.id).desc())
    )
    return [{"genre": genre, "count": count} for genre, count in result]
