from pathlib import Path
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    water_capacity_ml: int = Field(2000, description="Default water tank size in ml")
    coffee_capacity_g: int = Field(500, description="Default coffee hopper size in grams")
    state_backend: str = Field("file", description="State storage backend: file or memory")
    state_file: Path = Field(Path("/app/data/machine_state.json"), description="File path for state storage")
    allow_cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


