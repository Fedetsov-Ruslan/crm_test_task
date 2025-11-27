from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_db
from src.repositories.operator_repository import OperatorRepository
from src.repositories.contact_repository import ContactRepository
from src.schemas.operator import OperatorCreate, OperatorUpdate, OperatorResponse, OperatorListResponse
from src.services.distribution_service import DistributionService

router = APIRouter()


@router.post("/", response_model=OperatorResponse, status_code=status.HTTP_201_CREATED)
async def create_operator(operator_data: OperatorCreate, db: AsyncSession = Depends(get_async_db)):
    """Создать нового оператора"""
    operator_repo = OperatorRepository(db)
    operator = await operator_repo.create(operator_data)
    
    response = OperatorResponse.model_validate(operator)
    response.current_load = 0
    return response


@router.get("/", response_model=OperatorListResponse)
async def get_operators(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)):
    """Получить список всех операторов"""
    operator_repo = OperatorRepository(db)
    contact_repo = ContactRepository(db)

    operators = await operator_repo.get_all(skip=skip, limit=limit)
    total = await operator_repo.get_count()

    operator_responses = []
    for operator in operators:
        response = OperatorResponse.model_validate(operator)
        response.current_load = await contact_repo.get_active_contacts_count_by_operator(operator.id)
        operator_responses.append(response)

    return OperatorListResponse(operators=operator_responses, total=total)


@router.get("/{operator_id}", response_model=OperatorResponse)
async def get_operator(operator_id: int, db: AsyncSession = Depends(get_async_db)):
    """Получить оператора по ID"""
    operator_repo = OperatorRepository(db)
    contact_repo = ContactRepository(db)
    
    operator = await operator_repo.get_by_id(operator_id)
    if not operator:
        raise HTTPException(status_code=404, detail="Оператор не найден")
    
    response = OperatorResponse.model_validate(operator)
    response.current_load = await contact_repo.get_active_contacts_count_by_operator(operator.id)
    return response


@router.patch("/{operator_id}", response_model=OperatorResponse)
async def update_operator(operator_id: int, operator_data: OperatorUpdate, db: AsyncSession = Depends(get_async_db)):
    """Обновить оператора"""
    operator_repo = OperatorRepository(db)
    contact_repo = ContactRepository(db)
    
    operator = await operator_repo.update(operator_id, operator_data)
    if not operator:
        raise HTTPException(status_code=404, detail="Оператор не найден")
    
    response = OperatorResponse.model_validate(operator)
    response.current_load = await contact_repo.get_active_contacts_count_by_operator(operator.id)
    return response


@router.delete("/{operator_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_operator(operator_id: int, db: AsyncSession = Depends(get_async_db)):
    """Удалить оператора"""
    operator_repo = OperatorRepository(db)
    
    success = await operator_repo.delete(operator_id)
    if not success:
        raise HTTPException(status_code=404, detail="Оператор не найден")
    
    return None


@router.get("/{operator_id}/statistics")
async def get_operator_statistics(operator_id: int, db: AsyncSession = Depends(get_async_db)):
    """Получить статистику оператора"""
    operator_repo = OperatorRepository(db)
    
    operator = await operator_repo.get_by_id(operator_id)
    if not operator:
        raise HTTPException(status_code=404, detail="Оператор не найден")
    
    distribution_service = DistributionService(db)
    statistics = await distribution_service.get_operator_statistics(operator_id)
    
    return {
        "operator_id": operator_id,
        "operator_name": operator.name,
        **statistics
    }
