import os
from dotenv import load_dotenv
from pydantic import SecretStr

load_dotenv(override=True)

class Settings:
    RAW_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
    AZURE_OPENAI_ENDPOINT: str = RAW_ENDPOINT.split("/openai")[0].rstrip("/") if RAW_ENDPOINT else ""
    AZURE_OPENAI_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5.4-mini").strip()
    AZURE_OPENAI_API_VERSION: str = os.getenv("AZURE_OPENAI_API_VERSION", "2026-03-17").strip()
    AZURE_OPENAI_API_KEY: SecretStr = SecretStr(os.getenv("AZURE_OPENAI_API_KEY", "").strip())

settings = Settings()
