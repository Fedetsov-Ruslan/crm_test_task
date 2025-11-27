from fastapi import APIRouter
from src.api import operators, leads, sources, contacts, operator_sources

api_router = APIRouter()

# Подключаем все роутеры
api_router.include_router(operators.router, prefix="/operators", tags=["Операторы"])
api_router.include_router(leads.router, prefix="/leads", tags=["Лиды"])
api_router.include_router(sources.router, prefix="/sources", tags=["Источники"])
api_router.include_router(contacts.router, prefix="/contacts", tags=["Обращения"])
api_router.include_router(operator_sources.router, prefix="/operator-sources", tags=["Настройка распределения"])

__all__ = ["api_router"]

