import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/scanmyplate_bot")
    USDA_API_KEY: str = os.getenv("USDA_API_KEY", "")

    # Rate limits
    MAX_PHOTO_ANALYSES_PER_DAY: int = 10

    # Paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    KNOWLEDGE_BASE_DIR: str = os.path.join(BASE_DIR, "knowledge_base")

    # Gemini model
    GEMINI_MODEL: str = "gemini-2.5-flash"


settings = Settings()
