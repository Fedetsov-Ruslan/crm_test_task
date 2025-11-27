from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional, List
from src.models.operator_source import OperatorSource
from src.schemas.operator_source import OperatorSourceCreate, OperatorSourceUpdate


class OperatorSourceRepository:
    """Репозиторий для работы со связями оператор-источник"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, operator_source_id: int) -> Optional[OperatorSource]:
        """Получить связь по ID"""
        stmt = select(OperatorSource).options(
            selectinload(OperatorSource.operator),
            selectinload(OperatorSource.source)
        ).where(OperatorSource.id == operator_source_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_operator_and_source(self, operator_id: int, source_id: int) -> Optional[OperatorSource]:
        """Получить связь по оператору и источнику"""
        stmt = select(OperatorSource).where(
            OperatorSource.operator_id == operator_id,
            OperatorSource.source_id == source_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_source(self, source_id: int) -> List[OperatorSource]:
        """Получить все связи для источника"""
        stmt = select(OperatorSource).options(
            selectinload(OperatorSource.operator),
            selectinload(OperatorSource.source)
        ).where(OperatorSource.source_id == source_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_operator(self, operator_id: int) -> List[OperatorSource]:
        """Получить все связи для оператора"""
        stmt = select(OperatorSource).options(
            selectinload(OperatorSource.operator),
            selectinload(OperatorSource.source)
        ).where(OperatorSource.operator_id == operator_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[OperatorSource]:
        """Получить список всех связей"""
        stmt = select(OperatorSource).options(
            selectinload(OperatorSource.operator),
            selectinload(OperatorSource.source)
        ).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, operator_source_data: OperatorSourceCreate) -> OperatorSource:
        """Создать связь оператор-источник"""
        operator_source = OperatorSource(**operator_source_data.model_dump())
        self.db.add(operator_source)
        await self.db.commit()
        await self.db.refresh(operator_source)
        return operator_source

    async def update(self, operator_source_id: int, operator_source_data: OperatorSourceUpdate) -> Optional[OperatorSource]:
        """Обновить связь"""
        operator_source = await self.get_by_id(operator_source_id)
        if not operator_source:
            return None

        operator_source.weight = operator_source_data.weight
        await self.db.commit()
        await self.db.refresh(operator_source)
        return operator_source

    async def delete(self, operator_source_id: int) -> bool:
        """Удалить связь"""
        operator_source = await self.get_by_id(operator_source_id)
        if not operator_source:
            return False

        await self.db.delete(operator_source)
        await self.db.commit()
        return True

