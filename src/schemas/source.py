from pydantic import BaseModel, Field
from typing import Optional


class SourceBase(BaseModel):
    """Базовая схема источника"""
    name: str = Field(..., description="Название источника/бота")
    description: Optional[str] = Field(None, description="Описание источника")


class SourceCreate(SourceBase):
    """Схема создания источника"""
    pass


class SourceUpdate(BaseModel):
    """Схема обновления источника"""
    name: Optional[str] = None
    description: Optional[str] = None


class SourceResponse(SourceBase):
    """Схема ответа с источником"""
    id: int

    class Config:
        from_attributes = True


class SourceListResponse(BaseModel):
    """Схема списка источников"""
    sources: list[SourceResponse]
    total: int
