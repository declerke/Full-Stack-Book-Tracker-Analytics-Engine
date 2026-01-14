from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.book import Book, ReadingStatus

async def get_user_statistics(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(Book.status, func.count(Book.id))
        .where(Book.owner_id == user_id)
        .group_by(Book.status)
    )
    return dict(result.all())
