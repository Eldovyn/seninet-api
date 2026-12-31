from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Literal
from pydantic import Field


class Settings(BaseSettings):
    environment: Literal["dev", "staging", "production"] = "dev"

    app_name: str = "Competekuy API"
    debug: bool = False
    database_url: str = "sqlite:///./competekuy.db"

    port: int = Field(
        default=8000, ge=1, le=65535, description="Listen port, env: PORT"
    )

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    web_url: str = "http://localhost:3000"

    chain_id: str = "11155111"

    contract_address: str = ""

    private_key_signer: str = ""

    public_key_signer: str = ""

    jwt_secret_key: str

    jwt_algorithm: str

    @property
    def is_dev(self) -> bool:
        return self.environment == "dev"

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


settings = Settings()
