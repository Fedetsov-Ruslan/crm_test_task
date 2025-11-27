import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from config import settings
from src.database import create_db_and_tables
from src.api import api_router

# Импортируем все модели ДО создания lifespan
# Это гарантирует, что модели зарегистрированы в Base.metadata
import src.models  # noqa: F401

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    logger.info("Инициализация базы данных...")
    await create_db_and_tables()
    logger.info("✅ База данных и таблицы созданы")
    logger.info(f"✅ Приложение '{settings.app_name}' запущено")
    yield
    logger.info("✅ Приложение остановлено")


app = FastAPI(
    title=settings.app_name,
    description="Система распределения обращений между операторами CRM",
    version="1.0.0",
    debug=settings.debug,
    lifespan=lifespan
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    """Обработчик исключений, связанных с 422 - расширенный вывод в логи"""
    logger.error(f"Ошибка валидации для запроса: {request.url}")
    logger.error(f"Детали ошибки: {exc.errors()}")
    return ORJSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
