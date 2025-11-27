from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_db
from src.repositories.operator_repository import OperatorRepository
from src.repositories.source_repository import SourceRepository
from src.repositories.operator_source_repository import OperatorSourceRepository
from src.schemas.operator_source import OperatorSourceCreate, OperatorSourceUpdate, OperatorSourceResponse

router = APIRouter()


@router.post("/", response_model=OperatorSourceResponse, status_code=status.HTTP_201_CREATED)
async def create_operator_source(operator_source_data: OperatorSourceCreate, db: AsyncSession = Depends(get_async_db)):
    """
    Настроить оператора для источника с определенным весом.
    
    Вес определяет долю трафика, которую получит оператор.
    Например: оператор1 - вес 10, оператор2 - вес 30 = 25% и 75% соответственно.
    """
    operator_repo = OperatorRepository(db)
    source_repo = SourceRepository(db)
    operator_source_repo = OperatorSourceRepository(db)
    
    # Проверяем существование оператора и источника
    operator = await operator_repo.get_by_id(operator_source_data.operator_id)
    if not operator:
        raise HTTPException(status_code=404, detail="Оператор не найден")
    
    source = await source_repo.get_by_id(operator_source_data.source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Источник не найден")
    
    # Проверяем, не существует ли уже такая связь
    existing = await operator_source_repo.get_by_operator_and_source(
        operator_source_data.operator_id,
        operator_source_data.source_id
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Связь оператора с источником уже существует. Используйте PATCH для обновления веса."
        )
    
    operator_source = await operator_source_repo.create(operator_source_data)
    
    response = OperatorSourceResponse.model_validate(operator_source)
    response.operator_name = operator.name
    response.source_name = source.name
    
    return response


@router.get("/", response_model=list[OperatorSourceResponse])
async def get_operator_sources(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)):
    """Получить список всех связей операторов с источниками"""
    operator_source_repo = OperatorSourceRepository(db)
    
    operator_sources = await operator_source_repo.get_all(skip=skip, limit=limit)
    
    responses = []
    for op_source in operator_sources:
        response = OperatorSourceResponse.model_validate(op_source)
        response.operator_name = op_source.operator.name
        response.source_name = op_source.source.name
        responses.append(response)
    
    return responses


@router.get("/source/{source_id}", response_model=list[OperatorSourceResponse])
async def get_operators_for_source(source_id: int, db: AsyncSession = Depends(get_async_db)):
    """Получить всех операторов, настроенных для источника"""
    source_repo = SourceRepository(db)
    operator_source_repo = OperatorSourceRepository(db)
    
    source = await source_repo.get_by_id(source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Источник не найден")
    
    operator_sources = await operator_source_repo.get_by_source(source_id)
    
    responses = []
    for op_source in operator_sources:
        response = OperatorSourceResponse.model_validate(op_source)
        response.operator_name = op_source.operator.name
        response.source_name = op_source.source.name
        responses.append(response)
    
    return responses


@router.get("/operator/{operator_id}", response_model=list[OperatorSourceResponse])
async def get_sources_for_operator(operator_id: int, db: AsyncSession = Depends(get_async_db)):
    """Получить все источники, настроенные для оператора"""
    operator_repo = OperatorRepository(db)
    operator_source_repo = OperatorSourceRepository(db)
    
    operator = await operator_repo.get_by_id(operator_id)
    if not operator:
        raise HTTPException(status_code=404, detail="Оператор не найден")
    
    operator_sources = await operator_source_repo.get_by_operator(operator_id)
    
    responses = []
    for op_source in operator_sources:
        response = OperatorSourceResponse.model_validate(op_source)
        response.operator_name = op_source.operator.name
        response.source_name = op_source.source.name
        responses.append(response)
    
    return responses


@router.patch("/{operator_source_id}", response_model=OperatorSourceResponse)
async def update_operator_source(
    operator_source_id: int,
    operator_source_data: OperatorSourceUpdate,
    db: AsyncSession = Depends(get_async_db)
):
    """Обновить вес оператора для источника"""
    operator_source_repo = OperatorSourceRepository(db)
    
    operator_source = await operator_source_repo.update(operator_source_id, operator_source_data)
    if not operator_source:
        raise HTTPException(status_code=404, detail="Связь не найдена")
    
    response = OperatorSourceResponse.model_validate(operator_source)
    response.operator_name = operator_source.operator.name
    response.source_name = operator_source.source.name
    
    return response


@router.delete("/{operator_source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_operator_source(operator_source_id: int, db: AsyncSession = Depends(get_async_db)):
    """Удалить связь оператора с источником"""
    operator_source_repo = OperatorSourceRepository(db)
    
    success = await operator_source_repo.delete(operator_source_id)
    if not success:
        raise HTTPException(status_code=404, detail="Связь не найдена")
    
    return None
