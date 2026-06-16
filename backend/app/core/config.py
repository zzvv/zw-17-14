import os
from typing import Optional

class Settings:
    PROJECT_NAME: str = "智慧物业平台"
    VERSION: str = "1.0.0"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "property-secret-key-2024")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://property_user:property_pass@localhost/property_db?charset=utf8mb4"
    )
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads")

settings = Settings()
