from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Quote(Base):
    __tablename__ = "quotes"
    
    id = Column(Integer, primary_key=True, index=True)
    quote_text = Column(Text, nullable=False)
    page_number = Column(Integer, nullable=True)
    chapter = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    
    book = relationship("Book", back_populates="quotes")
