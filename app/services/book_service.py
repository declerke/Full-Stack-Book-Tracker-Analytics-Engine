from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate

async def create_book(db: AsyncSession, book_in: BookCreate, owner_id: int) -> Book:
    db_book = Book(**book_in.model_dump(), owner_id=owner_id)
    db.add(db_book)
    await db.commit()
    await db.refresh(db_book)
    return db_book

async def get_user_books(db: AsyncSession, owner_id: int):
    result = await db.execute(select(Book).where(Book.owner_id == owner_id))
    return result.scalars().all()
