from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from src.models.source import Source
from src.schemas.source import SourceCreate, SourceUpdate


class SourceRepository:
    """Репозиторий для работы с источниками"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, source_id: int) -> Optional[Source]:
        """Получить источник по ID"""
        stmt = select(Source).where(Source.id == source_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Source]:
        """Получить источник по имени"""
        stmt = select(Source).where(Source.name == name)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Source]:
        """Получить список всех источников"""
        stmt = select(Source).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_count(self) -> int:
        """Получить количество источников"""
        stmt = select(func.count()).select_from(Source)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def create(self, source_data: SourceCreate) -> Source:
        """Создать источник"""
        source = Source(**source_data.model_dump())
        self.db.add(source)
        await self.db.commit()
        await self.db.refresh(source)
        return source

    async def update(self, source_id: int, source_data: SourceUpdate) -> Optional[Source]:
        """Обновить источник"""
        source = await self.get_by_id(source_id)
        if not source:
            return None

        update_data = source_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(source, field, value)

        await self.db.commit()
        await self.db.refresh(source)
        return source

    async def delete(self, source_id: int) -> bool:
        """Удалить источник"""
        source = await self.get_by_id(source_id)
        if not source:
            return False

        await self.db.delete(source)
        await self.db.commit()
        return True

