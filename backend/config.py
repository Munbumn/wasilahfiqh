"""Konfigurasi terpusat aplikasi WasilahFiqh."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Pengaturan aplikasi yang dibaca dari file .env atau environment variables."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Identitas Aplikasi
    app_name: str = "WasilahFiqh — Asisten AI Fikih Terbimbing (Model Fatwa Hibrida)"
    app_version: str = "1.0.0"

    # Paths
    corpus_json_path: Path = BASE_DIR / "data" / "corpus" / "fatwa_corpus.json"
    pdf_dir: Path = BASE_DIR / "data" / "pdfs"
    index_dir: Path = BASE_DIR / "data" / "index"
    db_path: Path = BASE_DIR / "data" / "wasilahfiqh.db"

    # Konfigurasi LLM (auto | gemini | groq | local_extractive)
    llm_provider: str = "auto"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    # Parameter Guardrail Syariah & RAG
    similarity_threshold: float = 0.25
    high_confidence_threshold: float = 0.42
    top_k_retrieval: int = 4
    chunk_size: int = 850
    chunk_overlap: int = 150

    # Kredensial Role Verifikator / Ustadz (HITL)
    ustadz_username: str = "ustad"
    ustadz_password: str = "password"
    ustadz_display_name: str = "Admin"

    # Server
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_base_url: str = "http://127.0.0.1:8000"


settings = Settings()
