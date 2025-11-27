from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.ext.declarative import declarative_base

from config import settings

# Создаем асинхронный движок
engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
)

# Создаем фабрику асинхронных сессий
AsyncSessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,
    class_=AsyncSession,
)

Base = declarative_base()


async def get_async_db():
    """Dependency для получения асинхронной сессии БД"""
    async with AsyncSessionLocal() as session:
        yield session


async def create_db_and_tables():
    """
    Создание базы данных и таблиц.
    
    ВАЖНО: Перед вызовом этой функции должны быть импортированы все модели,
    чтобы они были зарегистрированы в Base.metadata
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
