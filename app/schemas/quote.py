from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class QuoteBase(BaseModel):
    quote_text: str = Field(..., min_length=1)
    page_number: Optional[int] = Field(None, ge=1)
    chapter: Optional[str] = Field(None, max_length=100)

class QuoteCreate(QuoteBase):
    book_id: int

class QuoteUpdate(BaseModel):
    quote_text: Optional[str] = Field(None, min_length=1)
    page_number: Optional[int] = Field(None, ge=1)
    chapter: Optional[str] = Field(None, max_length=100)

class Quote(QuoteBase):
    id: int
    book_id: int
    created_at: datetime
    
    model_config = {"from_attributes": True}
