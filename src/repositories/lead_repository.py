from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from src.models.lead import Lead
from src.schemas.lead import LeadCreate


class LeadRepository:
    """Репозиторий для работы с лидами"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, lead_id: int) -> Optional[Lead]:
        """Получить лида по ID"""
        stmt = select(Lead).where(Lead.id == lead_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_external_id(self, external_id: str) -> Optional[Lead]:
        """Получить лида по внешнему ID"""
        stmt = select(Lead).where(Lead.external_id == external_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Lead]:
        """Получить список всех лидов"""
        stmt = select(Lead).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_count(self) -> int:
        """Получить количество лидов"""
        stmt = select(func.count()).select_from(Lead)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def create(self, lead_data: LeadCreate) -> Lead:
        """Создать лида"""
        lead = Lead(**lead_data.model_dump())
        self.db.add(lead)
        await self.db.commit()
        await self.db.refresh(lead)
        return lead

    async def get_or_create(self, external_id: str, name: Optional[str] = None, 
                      phone: Optional[str] = None, email: Optional[str] = None) -> Lead:
        """Получить существующего лида или создать нового"""
        lead = await self.get_by_external_id(external_id)
        if lead:
            return lead

        lead_data = LeadCreate(
            external_id=external_id,
            name=name,
            phone=phone,
            email=email
        )
        return await self.create(lead_data)

