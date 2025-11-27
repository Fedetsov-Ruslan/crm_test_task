from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_db
from src.repositories.lead_repository import LeadRepository
from src.repositories.contact_repository import ContactRepository
from src.schemas.lead import LeadCreate, LeadResponse, LeadListResponse
from src.schemas.contact import ContactResponse

router = APIRouter()


@router.post("/", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead(lead_data: LeadCreate, db: AsyncSession = Depends(get_async_db)):
    """Создать нового лида"""
    lead_repo = LeadRepository(db)
    
    # Проверяем, не существует ли уже лид с таким external_id
    existing_lead = await lead_repo.get_by_external_id(lead_data.external_id)
    if existing_lead:
        raise HTTPException(
            status_code=400, 
            detail=f"Лид с external_id '{lead_data.external_id}' уже существует"
        )
    
    lead = await lead_repo.create(lead_data)
    return LeadResponse.model_validate(lead)


@router.get("/", response_model=LeadListResponse)
async def get_leads(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)):
    """Получить список всех лидов"""
    lead_repo = LeadRepository(db)
    
    leads = await lead_repo.get_all(skip=skip, limit=limit)
    total = await lead_repo.get_count()
    
    return LeadListResponse(
        leads=[LeadResponse.model_validate(lead) for lead in leads],
        total=total
    )


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: int, db: AsyncSession = Depends(get_async_db)):
    """Получить лида по ID"""
    lead_repo = LeadRepository(db)
    
    lead = await lead_repo.get_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Лид не найден")
    
    return LeadResponse.model_validate(lead)


@router.get("/{lead_id}/contacts", response_model=list[ContactResponse])
async def get_lead_contacts(lead_id: int, skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)):
    """Получить все обращения лида"""
    lead_repo = LeadRepository(db)
    contact_repo = ContactRepository(db)
    
    lead = await lead_repo.get_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Лид не найден")
    
    contacts = await contact_repo.get_by_lead_id(lead_id, skip=skip, limit=limit)
    
    # Обогащаем данные
    contact_responses = []
    for contact in contacts:
        response = ContactResponse.model_validate(contact)
        response.operator_name = contact.operator.name if contact.operator else None
        response.lead_name = contact.lead.name
        response.source_name = contact.source.name
        contact_responses.append(response)
    
    return contact_responses
