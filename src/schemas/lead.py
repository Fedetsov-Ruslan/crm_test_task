from pydantic import BaseModel, Field
from typing import Optional


class LeadBase(BaseModel):
    """Базовая схема лида"""
    external_id: str = Field(..., description="Внешний идентификатор лида")
    name: Optional[str] = Field(None, description="Имя лида")
    phone: Optional[str] = Field(None, description="Телефон лида")
    email: Optional[str] = Field(None, description="Email лида")


class LeadCreate(LeadBase):
    """Схема создания лида"""
    pass


class LeadResponse(LeadBase):
    """Схема ответа с лидом"""
    id: int

    class Config:
        from_attributes = True


class LeadListResponse(BaseModel):
    """Схема списка лидов"""
    leads: list[LeadResponse]
    total: int
