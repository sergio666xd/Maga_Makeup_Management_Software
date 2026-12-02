"""Backend environment variables (see .env.example and docs/arquitectura.md)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Postgres connection. On Vercel: session-mode pooler (*.pooler.supabase.com:5432).
    database_url: str = ""
    # Secret used to sign session tokens (ADR 0003). At least 32 random characters.
    session_secret: str = ""
    # Supabase Storage para las imágenes de productos (HU01). Solo en el backend.
    supabase_url: str = ""
    supabase_service_role_key: str = ""
    # Sin Supabase Storage, en local las imágenes se guardan en esta carpeta.
    imagenes_dir: str = ".local/imagenes"


@lru_cache
def get_settings() -> Settings:
    return Settings()
