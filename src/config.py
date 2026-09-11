import os

from dotenv import load_dotenv
from pydantic.v1 import BaseSettings


load_dotenv()

CHATWOOT_URL = os.getenv("CHATWOOT_URL")
CHATWOOT_TOKEN = os.getenv("CHATWOOT_TOKEN")
CHATWOOT_ACCOUNT_ID = os.getenv("CHATWOOT_ACCOUNT_ID")
CHATWOOT_BOT_ID = os.getenv("CHATWOOT_BOT_ID")

AI_WORKSTATION_URL = os.getenv("AI_WORKSTATION_URL")
AI_WORKSTATION_TOKEN = os.getenv("AI_WORKSTATION_TOKEN")

class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int = 3306
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    SECRET_KEY: str

    class Config:
        env_file = "../.env"
        case_sensitive = True


settings = Settings()