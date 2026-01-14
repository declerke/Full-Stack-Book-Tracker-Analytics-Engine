from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.core.database import get_db
from app.models.user import User
from app.models.book import Book
from app.models.quote import Quote
from app.schemas.quote import QuoteCreate, QuoteUpdate, Quote as QuoteSchema
from app.api.v1.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=QuoteSchema, status_code=status.HTTP_201_CREATED)
async def create_quote(quote_data: QuoteCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Book).where(and_(Book.id == quote_data.book_id, Book.owner_id == current_user.id)))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Book not found")
    quote = Quote(**quote_data.model_dump())
    db.add(quote)
    await db.commit()
    await db.refresh(quote)
    return quote

@router.get("/{quote_id}", response_model=QuoteSchema)
async def get_quote(quote_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Quote).join(Book).where(and_(Quote.id == quote_id, Book.owner_id == current_user.id)))
    quote = result.scalar_one_or_none()
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    return quote

@router.delete("/{quote_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_quote(quote_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Quote).join(Book).where(and_(Quote.id == quote_id, Book.owner_id == current_user.id)))
    quote = result.scalar_one_or_none()
    if not quote:
        raise HTTPException(status_code=404, detail="Quote not found")
    await db.delete(quote)
    await db.commit()
    return None
