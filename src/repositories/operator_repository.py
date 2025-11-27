from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional, List
from src.models.operator import Operator
from src.schemas.operator import OperatorCreate, OperatorUpdate


class OperatorRepository:
    """Репозиторий для работы с операторами"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, operator_id: int) -> Optional[Operator]:
        """Получить оператора по ID"""
        stmt = select(Operator).where(Operator.id == operator_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Operator]:
        """Получить список всех операторов"""
        stmt = select(Operator).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_count(self) -> int:
        """Получить количество операторов"""
        stmt = select(func.count()).select_from(Operator)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def create(self, operator_data: OperatorCreate) -> Operator:
        """Создать оператора"""
        operator = Operator(**operator_data.model_dump())
        self.db.add(operator)
        await self.db.commit()
        await self.db.refresh(operator)
        return operator

    async def update(self, operator_id: int, operator_data: OperatorUpdate) -> Optional[Operator]:
        """Обновить оператора"""
        operator = await self.get_by_id(operator_id)
        if not operator:
            return None

        update_data = operator_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(operator, field, value)

        await self.db.commit()
        await self.db.refresh(operator)
        return operator

    async def delete(self, operator_id: int) -> bool:
        """Удалить оператора"""
        operator = await self.get_by_id(operator_id)
        if not operator:
            return False

        await self.db.delete(operator)
        await self.db.commit()
        return True

    async def get_active_operators_for_source(self, source_id: int) -> List[Operator]:
        """Получить активных операторов для источника"""
        from src.models.operator_source import OperatorSource
        
        stmt = (
            select(Operator)
            .join(OperatorSource)
            .where(
                OperatorSource.source_id == source_id,
                Operator.is_active == True
            )
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

