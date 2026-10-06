import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.rabbitmq import RabbitMQManager
from src.config import QueueName
from src.webhook.manager import rabbitmq_handler

rabbitmq = RabbitMQManager(prefetch_count=5,
    poll_interval=1.0)

logger = logging.getLogger(__name__)

async def handle_ai_to_client(body: dict, message):
    """Обработка ответов от ИИ (например, для WebSocket)"""
    print(f"Получено от ИИ: {body}")
    await rabbitmq_handler(body)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Подключение
    await rabbitmq.connect()

    await rabbitmq.start_polling(
        queue_name=QueueName.QUEUE_REPLY.value,
        callback=handle_ai_to_client,
    )


    logger.info("Все polling-задачи запущены")

    yield

    # Остановка при выключении
    await rabbitmq.disconnect()