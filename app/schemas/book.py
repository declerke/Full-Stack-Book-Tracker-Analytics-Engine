from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, TYPE_CHECKING
from app.models.book import ReadingStatus

if TYPE_CHECKING:
    from app.schemas.quote import Quote

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    author: str = Field(..., min_length=1, max_length=200)
    isbn: Optional[str] = Field(None, max_length=20)
    genre: Optional[str] = Field(None, max_length=100)

class BookCreate(BookBase):
    status: ReadingStatus = ReadingStatus.WANT_TO_READ
    rating: Optional[float] = Field(None, ge=1, le=5)
    notes: Optional[str] = None

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    author: Optional[str] = Field(None, min_length=1, max_length=200)
    isbn: Optional[str] = Field(None, max_length=20)
    genre: Optional[str] = Field(None, max_length=100)
    status: Optional[ReadingStatus] = None
    rating: Optional[float] = Field(None, ge=1, le=5)
    notes: Optional[str] = None
    started_reading: Optional[datetime] = None
    finished_reading: Optional[datetime] = None

class Book(BookBase):
    id: int
    status: ReadingStatus
    rating: Optional[float] = None
    notes: Optional[str] = None
    started_reading: Optional[datetime] = None
    finished_reading: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    owner_id: int
    
    model_config = {"from_attributes": True}

class BookWithQuotes(Book):
    quotes: list["Quote"] = []
    
    model_config = {"from_attributes": True}

from app.schemas.quote import Quote
BookWithQuotes.model_rebuild()