from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ContactBase(BaseModel):
    """Базовая схема обращения"""
    message: Optional[str] = Field(None, description="Сообщение от лида")


class ContactCreate(BaseModel):
    """Схема создания обращения"""
    lead_external_id: str = Field(..., description="Внешний ID лида")
    lead_name: Optional[str] = Field(None, description="Имя лида (если новый)")
    lead_phone: Optional[str] = Field(None, description="Телефон лида (если новый)")
    lead_email: Optional[str] = Field(None, description="Email лида (если новый)")
    source_id: int = Field(..., description="ID источника")
    message: Optional[str] = Field(None, description="Сообщение от лида")


class ContactResponse(ContactBase):
    """Схема ответа с обращением"""
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]
    is_active: bool
    created_at: datetime
    closed_at: Optional[datetime]
    operator_name: Optional[str] = None
    lead_name: Optional[str] = None
    source_name: Optional[str] = None

    class Config:
        from_attributes = True


class ContactListResponse(BaseModel):
    """Схема списка обращений"""
    contacts: list[ContactResponse]
    total: int
