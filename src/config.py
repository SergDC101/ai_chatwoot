import os
from enum import Enum

from dotenv import load_dotenv
from pydantic.v1 import BaseSettings


load_dotenv()

CHATWOOT_URL = os.getenv("CHATWOOT_URL")
CHATWOOT_TOKEN = os.getenv("CHATWOOT_TOKEN")
CHATWOOT_ACCOUNT_ID = os.getenv("CHATWOOT_ACCOUNT_ID")
CHATWOOT_BOT_ID = os.getenv("CHATWOOT_BOT_ID")

AI_WORKSTATION_URL = os.getenv("AI_WORKSTATION_URL")
AI_WORKSTATION_TOKEN = os.getenv("AI_WORKSTATION_TOKEN")

RABBITMQ_HOST= os.getenv("RABBITMQ_HOST")
RABBITMQ_PORT= os.getenv("RABBITMQ_PORT")
RABBITMQ_USERNAME = os.getenv("RABBITMQ_USERNAME")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD")
RABBITMQ_QUEUE_REPLY = os.getenv("RABBITMQ_QUEUE_REPLY")

class QueueName(str, Enum):
    """Зарегламентированные названия очередей"""
    QUEUE_REPLY = RABBITMQ_QUEUE_REPLY


# Настройки очередей
QUEUE_CONFIG = {
    QueueName.QUEUE_REPLY: {
        "durable": True,
        "arguments": {
            "x-message-ttl": 3600000,
            "x-max-length": 100000,
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "ai_to_client_dead",
        }
    }
}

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