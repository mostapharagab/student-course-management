from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, SecretStr
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')
    DB_PASSWORD: SecretStr = SecretStr("1234")
    DB_NAME: str = "student_management"
    DB_HOST: str = "localhost"
    DB_USER: str = "postgres"
    DB_PORT: int = Field(default=5432, ge=0, le=65535)
    DB_ECHO: bool = False

    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD.get_secret_value()}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

@lru_cache
def get_settings():
    return Settings()  


