from pydantic import BaseModel, Field
from typing import Optional


class OperatorSourceBase(BaseModel):
    """Базовая схема связи оператор-источник"""
    operator_id: int = Field(..., description="ID оператора")
    source_id: int = Field(..., description="ID источника")
    weight: int = Field(..., description="Вес (приоритет) оператора для источника", gt=0)


class OperatorSourceCreate(OperatorSourceBase):
    """Схема создания связи оператор-источник"""
    pass


class OperatorSourceUpdate(BaseModel):
    """Схема обновления связи оператор-источник"""
    weight: int = Field(..., description="Вес (приоритет) оператора для источника", gt=0)


class OperatorSourceResponse(OperatorSourceBase):
    """Схема ответа со связью оператор-источник"""
    id: int
    operator_name: Optional[str] = None
    source_name: Optional[str] = None

    class Config:
        from_attributes = True
