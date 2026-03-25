from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    model_name: str = "deepseek-chat"
    sqlite_path: str = str(ROOT_DIR / "backend/storage/sqlite/metadata.db")
    chroma_persist_dir: str = str(ROOT_DIR / "backend/storage/chroma")
    upload_dir: str = str(ROOT_DIR / "backend/storage/raw")

    model_config = SettingsConfigDict(env_file=str(ROOT_DIR / ".env"), extra="ignore")


settings = Settings()
