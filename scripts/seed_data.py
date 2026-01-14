import asyncio
import sys
from pathlib import Path
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta, UTC

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import AsyncSessionLocal, engine
from app.models.user import User
from app.models.book import Book, ReadingStatus
from app.models.quote import Quote

async def get_existing_user(session: AsyncSession, username: str) -> User:
    result = await session.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()

async def clear_existing_data(session: AsyncSession, user: User):
    await session.execute(delete(Quote).where(Quote.book_id.in_(
        select(Book.id).where(Book.owner_id == user.id)
    )))
    await session.execute(delete(Book).where(Book.owner_id == user.id))
    await session.flush()

async def create_sample_books(session: AsyncSession, user: User):
    now = datetime.now(UTC)
    
    sample_books = [
        {
            "title": "The Pragmatic Programmer",
            "author": "David Thomas, Andrew Hunt",
            "isbn": "978-0135957059",
            "genre": "Technology",
            "status": ReadingStatus.FINISHED,
            "rating": 5.0,
            "notes": "Essential development philosophy.",
            "finished_reading": now - timedelta(days=5)
        },
        {
            "title": "Clean Code",
            "author": "Robert C. Martin",
            "isbn": "978-0132350884",
            "genre": "Technology",
            "status": ReadingStatus.FINISHED,
            "rating": 4.5,
            "notes": "Writing code for humans.",
            "finished_reading": now - timedelta(days=35)
        },
        {
            "title": "Dune",
            "author": "Frank Herbert",
            "isbn": "978-0441172719",
            "genre": "Sci-Fi",
            "status": ReadingStatus.FINISHED,
            "rating": 5.0,
            "notes": "A masterpiece of world-building.",
            "finished_reading": now - timedelta(days=65)
        },
        {
            "title": "The Psychology of Money",
            "author": "Morgan Housel",
            "isbn": "978-0857197689",
            "genre": "Finance",
            "status": ReadingStatus.FINISHED,
            "rating": 4.0,
            "notes": "Timeless lessons on wealth and greed.",
            "finished_reading": now - timedelta(days=95)
        },
        {
            "title": "Deep Work",
            "author": "Cal Newport",
            "isbn": "978-1455586691",
            "genre": "Productivity",
            "status": ReadingStatus.FINISHED,
            "rating": 4.8,
            "notes": "Focus in a distracted world.",
            "finished_reading": now - timedelta(days=125)
        },
        {
            "title": "Project Hail Mary",
            "author": "Andy Weir",
            "isbn": "978-0593135204",
            "genre": "Sci-Fi",
            "status": ReadingStatus.CURRENTLY_READING,
            "rating": None,
            "notes": "Science-heavy survival story.",
            "started_reading": now - timedelta(days=10)
        },
        {
            "title": "The Midnight Library",
            "author": "Matt Haig",
            "isbn": "978-0525559474",
            "genre": "Fiction",
            "status": ReadingStatus.WANT_TO_READ,
            "rating": None,
            "notes": "Exploring different lives."
        }
    ]
    
    books = []
    for book_data in sample_books:
        book = Book(**book_data, owner_id=user.id)
        session.add(book)
        books.append(book)
    
    await session.flush()
    return books

async def create_sample_quotes(session: AsyncSession, books: list):
    if not books:
        return
    target_book = next((b for b in books if b.title == "The Pragmatic Programmer"), books[0])
    quotes = [
        {"quote_text": "Care about your craft.", "page_number": 2, "book_id": target_book.id},
        {"quote_text": "Don't live with broken windows.", "page_number": 4, "book_id": target_book.id}
    ]
    for quote_data in quotes:
        quote = Quote(**quote_data)
        session.add(quote)

async def main():
    print(f"🌱 Re-seeding database for user: declerke...")
    try:
        async with AsyncSessionLocal() as session:
            user = await get_existing_user(session, "declerke")
            if not user:
                print("✗ Error: User 'declerke' not found.")
                return 1
            
            print("Cleaning old data to avoid ISBN conflicts...")
            await clear_existing_data(session, user)
            
            print("Populating library with varied completion dates...")
            added_books = await create_sample_books(session, user)
            
            print("Adding contextual quotes...")
            await create_sample_quotes(session, added_books)
            
            await session.commit()
            print("✓ Database refreshed successfully!")
    except Exception as e:
        print(f"✗ Error seeding database: {e}")
        return 1
    finally:
        await engine.dispose()
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)