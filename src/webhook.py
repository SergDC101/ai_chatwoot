import os
import uuid

from fastapi import Request, APIRouter
from loguru import logger

from src.api.chatwoot import ChatWootAPI
from src.api.ai_workstation import request_ai, request_ai_async

router = APIRouter()

chatwoot = ChatWootAPI(os.getenv("CHATWOOT_URL"),
                       os.getenv("CHATWOOT_TOKEN"),
                       os.getenv("CHATWOOT_ACCOUNT_ID"),
                       os.getenv("CHATWOOT_BOT_ID")
                       )

chatwoot_bot_id = int(os.getenv('CHATWOOT_BOT_ID'))


@router.post("/")
async def webhook(request: Request):
    body = await request.json()
    message = body.get("content")
    logger.info(body)
    # Обработку сообщение добавить в отдельный класс

    if body['event'] == "message_created":
        conversation_id = body['conversation']['messages'][0]['conversation_id']

        if chatwoot_bot_id != body['conversation']['messages'][0]['sender']['id']:
            dialog_id = str(uuid.uuid4())
            logger.info("Обработка запроса dialog_id: " + dialog_id)

            await chatwoot.change_typing_status(conversation_id, True)
            answer = await request_ai_async(message,
                                            "bqXGEDLHdw42Rznnib8FMpFFX8VWU7jIHzSvYqyxILx4SSeYgMVKJlkMPtuKDl8R",
                                            conversation_id,
                                            "ch_odrjuS7oAxJA6ZMVRcJUQd0g0rhkZWbc")
            logger.info(answer)
            await chatwoot.change_typing_status(conversation_id, False)
            if not answer['need_operator']:
                response = await chatwoot.create_new_message(conversation_id,
                                                             answer['text'],
                                                             answer['content_type'],
                                                             answer['items'],
                                                             )
            else:
                response = await chatwoot.create_new_message(conversation_id,
                                                             "Перевожу на оператора(типа)",
                                                             "text"
                                                             )

            print(response)

    elif body['event'] == "message_updated":
        # Проверяем, что это ответ от пользователя (incoming)
        if body['message_type'] == 'outgoing':
            # Извлекаем submitted_values из content_attributes
            content_attributes = body.get('content_attributes', {})
            submitted_values = content_attributes.get('submitted_values', [])

            # Если есть выбранные значения
            if submitted_values:
                # Извлекаем названия (title) из всех выбранных значений
                selected_titles = [item['title'] for item in submitted_values]

                logger.info(f"Пользователь выбрал: {selected_titles}")

                # Получаем conversation_id
                conversation_id = body['conversation']['id']

                # Формируем сообщение для AI с информацией о выборе пользователя
                user_choice_message = f"Пользователь выбрал: {', '.join(selected_titles)}"

                # Отправляем в AI метод
                answer = await request_ai_async(user_choice_message,
                                                "bqXGEDLHdw42Rznnib8FMpFFX8VWU7jIHzSvYqyxILx4SSeYgMVKJlkMPtuKDl8R",
                                                conversation_id,
                                                "ch_odrjuS7oAxJA6ZMVRcJUQd0g0rhkZWbc")

                # Отправляем ответ пользователю
                await chatwoot.change_typing_status(conversation_id, True)

                if not answer['need_operator']:
                    response = await chatwoot.create_new_message(conversation_id,
                                                                 answer['text'],
                                                                 answer['content_type'],
                                                                 answer['items'],
                                                                 )
                else:
                    response = await chatwoot.create_new_message(conversation_id,
                                                                 "Перевожу на оператора(типа)",
                                                                 "text"
                                                                 )

                await chatwoot.change_typing_status(conversation_id, False)
                logger.info(f"Ответ отправлен: {response}")
            else:
                logger.info("Нет submitted_values в сообщении")
        else:
            logger.info(f"Пропускаем сообщение типа: {body['message_type']}")

    return {"status": "ok"}
