from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки приложения"""
    app_name: str = "CRM Lead Distribution System"
    database_url: str = "sqlite+aiosqlite:///./crm.db"
    debug: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
