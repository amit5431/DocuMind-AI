import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")


def _read_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError as error:
        raise ValueError(f"{name} must be an integer.") from error


def _read_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError as error:
        raise ValueError(f"{name} must be a number.") from error


class Settings:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    EMBEDDING_MODEL = os.getenv(
        "EMBEDDING_MODEL",
        "gemini-embedding-001"
    )

    CHUNK_SIZE = _read_int("CHUNK_SIZE", 1000)
    CHUNK_OVERLAP = _read_int("CHUNK_OVERLAP", 200)
    TOP_K = _read_int("TOP_K", 5)
    MAX_UPLOAD_SIZE_MB = _read_int("MAX_UPLOAD_SIZE_MB", 20)
    MIN_RELEVANCE_SCORE = _read_float("MIN_RELEVANCE_SCORE", 0.3)

    DATA_DIR = BASE_DIR / "data"
    UPLOAD_DIR = DATA_DIR / "uploads"
    INDEX_DIR = DATA_DIR / "indexes"

    @classmethod
    def validate(cls):
        if not cls.GEMINI_API_KEY or not cls.GEMINI_API_KEY.strip():
            raise ValueError(
                "GEMINI_API_KEY is required. Add it to the project .env file."
            )

        if not cls.GEMINI_MODEL or not cls.GEMINI_MODEL.strip():
            raise ValueError("GEMINI_MODEL must not be empty.")
        if not cls.EMBEDDING_MODEL or not cls.EMBEDDING_MODEL.strip():
            raise ValueError("EMBEDDING_MODEL must not be empty.")
        if cls.CHUNK_SIZE <= 0:
            raise ValueError("CHUNK_SIZE must be positive")
        if not 0 <= cls.CHUNK_OVERLAP < cls.CHUNK_SIZE:
            raise ValueError(
                "CHUNK_OVERLAP must be smaller than CHUNK_SIZE"
            )
        if cls.TOP_K <= 0:
            raise ValueError("TOP_K must be positive")
        if cls.MAX_UPLOAD_SIZE_MB <= 0:
            raise ValueError("MAX_UPLOAD_SIZE_MB must be positive.")
        if not 0.0 <= cls.MIN_RELEVANCE_SCORE <= 1.0:
            raise ValueError("MIN_RELEVANCE_SCORE must be between 0 and 1.")


Settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
Settings.INDEX_DIR.mkdir(parents=True, exist_ok=True)