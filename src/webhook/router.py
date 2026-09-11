from fastapi import Request, APIRouter
from loguru import logger

from src.webhook.manager import webhook_handler

router = APIRouter()


@router.post("/")
async def webhook(request: Request):
    body = await request.json()
    logger.info(body)
    await webhook_handler(body)