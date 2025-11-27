from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from src.database import Base


class Source(Base):
    """Модель источника/бота"""
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)
    description = Column(String, nullable=True)

    contacts = relationship("Contact", back_populates="source")
    operator_weights = relationship("OperatorSource", back_populates="source", cascade="all, delete-orphan")
