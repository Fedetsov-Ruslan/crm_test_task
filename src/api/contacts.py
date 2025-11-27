from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_db
from src.repositories.contact_repository import ContactRepository
from src.repositories.source_repository import SourceRepository
from src.schemas.contact import ContactCreate, ContactResponse, ContactListResponse
from src.services.distribution_service import DistributionService

router = APIRouter()


@router.post("/", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(contact_data: ContactCreate, db: AsyncSession = Depends(get_async_db)):
    """
    Создать новое обращение с автоматическим распределением оператора.
    
    Логика:
    1. Находит или создает лида по external_id
    2. Выбирает подходящего оператора для источника с учетом весов и нагрузки
    3. Создает обращение
    
    Если нет доступных операторов, обращение создается без назначенного оператора.
    """
    source_repo = SourceRepository(db)
    
    # Проверяем существование источника
    source = await source_repo.get_by_id(contact_data.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Источник не найден")
    
    # Используем сервис распределения для создания обращения
    distribution_service = DistributionService(db)
    contact, error_message = await distribution_service.create_contact(contact_data)
    
    # Формируем ответ
    response = ContactResponse.model_validate(contact)
    response.operator_name = contact.operator.name if contact.operator else None
    response.lead_name = contact.lead.name
    response.source_name = contact.source.name
    
    # Если не удалось назначить оператора, добавляем информацию в ответ
    if error_message:
        # Можно добавить предупреждение в response через headers
        pass
    
    return response


@router.get("/", response_model=ContactListResponse)
async def get_contacts(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)):
    """Получить список всех обращений"""
    contact_repo = ContactRepository(db)
    
    contacts = await contact_repo.get_all(skip=skip, limit=limit)
    total = await contact_repo.get_count()
    
    # Обогащаем данные
    contact_responses = []
    for contact in contacts:
        response = ContactResponse.model_validate(contact)
        response.operator_name = contact.operator.name if contact.operator else None
        response.lead_name = contact.lead.name
        response.source_name = contact.source.name
        contact_responses.append(response)
    
    return ContactListResponse(contacts=contact_responses, total=total)


@router.get("/{contact_id}", response_model=ContactResponse)
async def get_contact(contact_id: int, db: AsyncSession = Depends(get_async_db)):
    """Получить обращение по ID"""
    contact_repo = ContactRepository(db)
    
    contact = await contact_repo.get_by_id(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Обращение не найдено")
    
    response = ContactResponse.model_validate(contact)
    response.operator_name = contact.operator.name if contact.operator else None
    response.lead_name = contact.lead.name
    response.source_name = contact.source.name
    
    return response


@router.post("/{contact_id}/close", response_model=ContactResponse)
async def close_contact(contact_id: int, db: AsyncSession = Depends(get_async_db)):
    """Закрыть обращение (пометить как неактивное)"""
    contact_repo = ContactRepository(db)
    
    contact = await contact_repo.close_contact(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Обращение не найдено")
    
    response = ContactResponse.model_validate(contact)
    response.operator_name = contact.operator.name if contact.operator else None
    response.lead_name = contact.lead.name
    response.source_name = contact.source.name
    
    return response
