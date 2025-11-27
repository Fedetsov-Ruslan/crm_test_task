from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional, List
from src.models.contact import Contact


class ContactRepository:
    """Репозиторий для работы с обращениями"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, contact_id: int) -> Optional[Contact]:
        """Получить обращение по ID"""
        stmt = select(Contact).options(
            selectinload(Contact.operator),
            selectinload(Contact.lead),
            selectinload(Contact.source)
        ).where(Contact.id == contact_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Contact]:
        """Получить список всех обращений"""
        stmt = select(Contact).options(
            selectinload(Contact.operator),
            selectinload(Contact.lead),
            selectinload(Contact.source)
        ).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_count(self) -> int:
        """Получить количество обращений"""
        stmt = select(func.count()).select_from(Contact)
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def get_by_lead_id(self, lead_id: int, skip: int = 0, limit: int = 100) -> List[Contact]:
        """Получить обращения лида"""
        stmt = select(Contact).options(
            selectinload(Contact.operator),
            selectinload(Contact.lead),
            selectinload(Contact.source)
        ).where(Contact.lead_id == lead_id).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_operator_id(self, operator_id: int, skip: int = 0, limit: int = 100) -> List[Contact]:
        """Получить обращения оператора"""
        stmt = select(Contact).options(
            selectinload(Contact.operator),
            selectinload(Contact.lead),
            selectinload(Contact.source)
        ).where(Contact.operator_id == operator_id).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_active_contacts_count_by_operator(self, operator_id: int) -> int:
        """Получить количество активных обращений оператора"""
        stmt = select(func.count()).select_from(Contact).where(
            Contact.operator_id == operator_id,
            Contact.is_active == True
        )
        result = await self.db.execute(stmt)
        return result.scalar_one()

    async def create(self, lead_id: int, source_id: int, operator_id: Optional[int], 
               message: Optional[str] = None) -> Contact:
        """Создать обращение"""
        contact = Contact(
            lead_id=lead_id,
            source_id=source_id,
            operator_id=operator_id,
            message=message
        )
        self.db.add(contact)
        await self.db.commit()
        await self.db.refresh(contact)
        return contact

    async def close_contact(self, contact_id: int) -> Optional[Contact]:
        """Закрыть обращение"""
        from datetime import datetime

        contact = await self.get_by_id(contact_id)
        if not contact:
            return None

        contact.is_active = False
        contact.closed_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(contact)
        return contact
