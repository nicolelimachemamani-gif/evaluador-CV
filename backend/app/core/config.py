from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración leída de variables de entorno o de un archivo .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Evaluador de CV con IA"
    database_url: str = "sqlite:///./evaluador.db"

    # Proveedor de IA: "demo" funciona sin clave, ideal para probar y para CI.
    ia_provider: Literal["demo", "claude", "gemini"] = "demo"
    anthropic_api_key: str | None = None
    claude_model: str = "claude-opus-5-5"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash"
    # Si el modelo principal está saturado (error 503), se prueban estos en orden.
    gemini_modelos_respaldo: list[str] = ["gemini-flash-latest", "gemini-flash-lite-latest"]

    max_pdf_mb: int = 5
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
