from pydantic import BaseModel, Field
from typing import Optional


class OperatorBase(BaseModel):
    """Базовая схема оператора"""
    name: str = Field(..., description="Имя оператора")
    is_active: bool = Field(True, description="Активен ли оператор")
    max_active_leads: int = Field(10, description="Максимальное количество активных лидов", gt=0)


class OperatorCreate(OperatorBase):
    """Схема создания оператора"""
    pass


class OperatorUpdate(BaseModel):
    """Схема обновления оператора"""
    name: Optional[str] = None
    is_active: Optional[bool] = None
    max_active_leads: Optional[int] = Field(None, gt=0)


class OperatorResponse(OperatorBase):
    """Схема ответа с оператором"""
    id: int
    current_load: Optional[int] = Field(0, description="Текущая нагрузка (активные обращения)")

    class Config:
        from_attributes = True


class OperatorListResponse(BaseModel):
    """Схема списка операторов"""
    operators: list[OperatorResponse]
    total: int
