# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Plane"
    
    # Postgres configurations from existing environment
    POSTGRES_USER: str = "plane"
    POSTGRES_PASSWORD: str = "plane"
    POSTGRES_HOST: str = "plane-db"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "plane"

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        return f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Redis settings
    REDIS_HOST: str = "plane-redis"
    REDIS_PORT: int = 6379

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    # Session cookie settings matching Django
    SESSION_COOKIE_NAME: str = "session-id"
    ADMIN_SESSION_COOKIE_NAME: str = "admin-session-id"



settings = Settings()
