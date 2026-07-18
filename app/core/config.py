from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-backed settings for the API and its adapters."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ontology_path: Path = Path("ontology/domain.ttl")
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "ontology-password"
    mysql_dsn: str = "mysql+pymysql://ontology:ontology@localhost:3306/ontology_rdm"
    upload_dir: Path = Path("uploads")
    frontend_dir: Path | None = None
    max_upload_bytes: int = Field(default=52_428_800, gt=0)
