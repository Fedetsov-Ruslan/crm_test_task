from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from src.database import Base


class Operator(Base):
    """Модель оператора"""
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    max_active_leads = Column(Integer, default=10, nullable=False)

    contacts = relationship("Contact", back_populates="operator")
    source_weights = relationship("OperatorSource", back_populates="operator", cascade="all, delete-orphan")
