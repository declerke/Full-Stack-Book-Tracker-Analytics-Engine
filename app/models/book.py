from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base

class ReadingStatus(str, enum.Enum):
    WANT_TO_READ = "want_to_read"
    CURRENTLY_READING = "currently_reading"
    FINISHED = "finished"
    DNF = "did_not_finish"

class Book(Base):
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    author = Column(String, nullable=False, index=True)
    isbn = Column(String, unique=True, nullable=True)
    genre = Column(String, index=True, nullable=True)
    status = Column(
        Enum(ReadingStatus),
        default=ReadingStatus.WANT_TO_READ,
        nullable=False
    )
    rating = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)
    started_reading = Column(DateTime(timezone=True), nullable=True)
    finished_reading = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    owner = relationship("User", back_populates="books")
    quotes = relationship("Quote", back_populates="book", cascade="all, delete-orphan")
