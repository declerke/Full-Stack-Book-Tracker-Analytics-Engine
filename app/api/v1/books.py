from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.user import User
from app.models.book import Book, ReadingStatus
from app.schemas.book import BookCreate, BookUpdate, Book as BookSchema, BookWithQuotes
from app.api.v1.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[BookSchema])
async def get_books(
    status: Optional[ReadingStatus] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    query = select(Book).where(Book.owner_id == current_user.id)
    if status:
        query = query.where(Book.status == status)
    query = query.offset(skip).limit(limit).order_by(Book.created_at.desc())
    result = await db.execute(query)
    return result.scalars().all()

@router.get("/{book_id}", response_model=BookWithQuotes)
async def get_book(book_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Book).options(selectinload(Book.quotes)).where(and_(Book.id == book_id, Book.owner_id == current_user.id))
    )
    book = result.scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.post("/", response_model=BookSchema, status_code=status.HTTP_201_CREATED)
async def create_book(book_data: BookCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if book_data.isbn:
        result = await db.execute(select(Book).where(and_(Book.isbn == book_data.isbn, Book.owner_id == current_user.id)))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Book with this ISBN already exists")
    book = Book(**book_data.model_dump(), owner_id=current_user.id)
    if book.status == ReadingStatus.CURRENTLY_READING and not book.started_reading:
        book.started_reading = datetime.utcnow()
    if book.status == ReadingStatus.FINISHED and not book.finished_reading:
        book.finished_reading = datetime.utcnow()
    db.add(book)
    await db.commit()
    await db.refresh(book)
    return book

@router.put("/{book_id}", response_model=BookSchema)
async def update_book(book_id: int, book_data: BookUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Book).where(and_(Book.id == book_id, Book.owner_id == current_user.id)))
    book = result.scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    update_data = book_data.model_dump(exclude_unset=True)
    if update_data.get("status") == ReadingStatus.CURRENTLY_READING and not book.started_reading:
        update_data["started_reading"] = datetime.utcnow()
    if update_data.get("status") == ReadingStatus.FINISHED and not book.finished_reading:
        update_data["finished_reading"] = datetime.utcnow()
    for field, value in update_data.items():
        setattr(book, field, value)
    await db.commit()
    await db.refresh(book)
    return book

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Book).where(and_(Book.id == book_id, Book.owner_id == current_user.id)))
    book = result.scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    await db.delete(book)
    await db.commit()
    return None