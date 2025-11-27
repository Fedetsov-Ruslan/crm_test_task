from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_db
from src.repositories.source_repository import SourceRepository
from src.schemas.source import SourceCreate, SourceUpdate, SourceResponse, SourceListResponse

router = APIRouter()


@router.post("/", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create_source(source_data: SourceCreate, db: AsyncSession = Depends(get_async_db)):
    """Создать новый источник (бот)"""
    source_repo = SourceRepository(db)
    
    # Проверяем, не существует ли уже источник с таким именем
    existing_source = await source_repo.get_by_name(source_data.name)
    if existing_source:
        raise HTTPException(
            status_code=400,
            detail=f"Источник с именем '{source_data.name}' уже существует"
        )
    
    source = await source_repo.create(source_data)
    return SourceResponse.model_validate(source)


@router.get("/", response_model=SourceListResponse)
async def get_sources(skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_async_db)):
    """Получить список всех источников"""
    source_repo = SourceRepository(db)
    
    sources = await source_repo.get_all(skip=skip, limit=limit)
    total = await source_repo.get_count()
    
    return SourceListResponse(
        sources=[SourceResponse.model_validate(source) for source in sources],
        total=total
    )


@router.get("/{source_id}", response_model=SourceResponse)
async def get_source(source_id: int, db: AsyncSession = Depends(get_async_db)):
    """Получить источник по ID"""
    source_repo = SourceRepository(db)
    
    source = await source_repo.get_by_id(source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Источник не найден")
    
    return SourceResponse.model_validate(source)


@router.patch("/{source_id}", response_model=SourceResponse)
async def update_source(source_id: int, source_data: SourceUpdate, db: AsyncSession = Depends(get_async_db)):
    """Обновить источник"""
    source_repo = SourceRepository(db)
    
    source = await source_repo.update(source_id, source_data)
    if not source:
        raise HTTPException(status_code=404, detail="Источник не найден")
    
    return SourceResponse.model_validate(source)


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_source(source_id: int, db: AsyncSession = Depends(get_async_db)):
    """Удалить источник"""
    source_repo = SourceRepository(db)
    
    success = await source_repo.delete(source_id)
    if not success:
        raise HTTPException(status_code=404, detail="Источник не найден")
    
    return None
