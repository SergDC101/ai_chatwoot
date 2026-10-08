import uuid

from loguru import logger

from src.api.ai_workstation import WorkstationAPI
from src.api.chatwoot import ChatWootAPI
from src.database import SessionLocal
from src.permission.manager import get_tokens
from src.utils.chatwoot_parser import get_meta_data_sender

db = SessionLocal()
chatwoot = ChatWootAPI()
chatwoot_bot_id = int(chatwoot.bot_id)
workstation = WorkstationAPI()


async def webhook_handler(body: dict):
    message = body.get("content")
    # Обработку сообщение добавить в отдельный класс
    if body['event'] == "message_created":
        conversation_id = body['conversation']['messages'][0]['conversation_id']
        if chatwoot_bot_id != body['conversation']['messages'][0]['sender']['id']:
            dialog_id = str(uuid.uuid4())
            logger.info("Обработка запроса dialog_id: " + dialog_id)
            await chatwoot.change_typing_status(conversation_id, True)
            pub_token = await chatwoot.get_token(body['inbox']['id'])
            print(pub_token)
            token = get_tokens(db, pub_token)
            print(token)
            if len(token) > 0:
                meta_data = get_meta_data_sender(body)
                answer = await workstation.send_message(message,
                                                        token[0]['external_token'],
                                                        conversation_id,
                                                        await chatwoot.get_history(conversation_id, 30),
                                                        name=meta_data['name'], phone = meta_data['phone_number']
                                                        )
                logger.info(answer)


            else:
                await chatwoot.change_typing_status(conversation_id, False)
                response = await chatwoot.create_new_message(conversation_id,
                                                             "Нет доступных источников"
                                                             )


async def rabbitmq_handler(body: dict):
    try:
        status = body['answer']['status']
        conversation_id = body['answer']['data']['conversation_id']
        answer = body['answer']['answer']
        if status == "success":
            await chatwoot.change_typing_status(conversation_id, False)
            response = await chatwoot.create_new_message(conversation_id, answer)
        else:
            logger.info("Ошибка ответа AiWorkstation")

            await chatwoot.change_typing_status(conversation_id, False)
            response = await chatwoot.create_new_message(conversation_id, "Технические неполадки. Попробуйте позже")
    except Exception as e:
        logger.info("Ошибка обработки RabbitMQ", body)

