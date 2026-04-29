import asyncio
from typing import Dict, Any
import requests


from src.utils.websocket import WebSocketClient


async def auth(login: str, password: str) -> str:
    url = "http://192.168.100.118:8000/api/login/"
    json = {
        "email": login,
        "password": password
    }
    response = requests.post(url=url, json=json)
    token = response.json()['token']
    print(token)
    return token

async def request_ai(message: str, token: str):
    url = "http://192.168.100.118:8000/api/cabinet/ai-chat"
    json = {
        "department_id": 8,
        "message": message
    }
    headers = {"authorization": "Bearer 7|7kqxMmx45pDhEsN6cHc0YJLCFHueWnQkRHdLWI8R4e52afc7"}

    response = requests.post(url=url, json=json, headers=headers)
    data = response.json()['reply']

    result = {
        "text": data.get("text", ""),
        "need_operator": data.get("need_operator", False)
    }

    variables = data.get("variables", [])

    if variables and len(variables) > 0:
        result["content_type"] = "input_select"

        # Формируем items
        items = []
        for index, variable in enumerate(variables):
            items.append({
                "title": variable,
                "value": str(index)  # или f"option_{index}", можно настроить
            })

        result["items"] = items
    else:
        result["content_type"] = "text"
        result["items"] = None

    print(result)

    return result




async def request_ai_async(message: str, token: str, conversation_id, aw_token:str) -> Dict[str, Any]:
    ws_client = WebSocketClient()

    try:
        # 1. СНАЧАЛА подключаемся к WebSocket
        await ws_client.connect(conversation_id)

        # 2. ПОТОМ отправляем сообщение через REST API
        url = f"http://192.168.100.118:8000/api/inbound/{aw_token}"
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'Authorization': f'Bearer {token}',
            'X-Conversation-Id': str(conversation_id),
        }
        data = {"message": message}

        print(f"📤 Отправка REST запроса: {message}")
        response = requests.post(url, headers=headers, json=data)

        if response.status_code != 200:
            raise Exception(f"REST API error: {response.status_code} - {response.text}")

        print(f"✅ REST запрос отправлен, статус: {response.status_code}")

        # 3. Ждем ПЕРВЫЙ ответ от WebSocket (соединение закроется автоматически)
        ai_data = await ws_client.receive_first_response(timeout=60)

        # 4. Форматируем результат
        result = {
            "text": ai_data.get("text", ""),
            "need_operator": ai_data.get("need_operator", False)
        }

        variables = ai_data.get("variables", [])

        if variables and len(variables) > 0:
            result["content_type"] = "input_select"

            # Формируем items
            items = []
            for index, variable in enumerate(variables):
                items.append({
                    "title": variable,
                    "value": str(index)  # или f"option_{index}", можно настроить
                })

            result["items"] = items
        else:
            result["content_type"] = "text"
            result["items"] = None

        print(result)

        return result

    except Exception as e:
        # В случае ошибки тоже закрываем соединение
        await ws_client.close()
        raise e


if __name__ == '__main__':
    asyncio.run(
        request_ai_async(
            message="что такое распредели?",
            token="bqXGEDLHdw42Rznnib8FMpFFX8VWU7jIHzSvYqyxILx4SSeYgMVKJlkMPtuKDl8R",
            conversation_id="test3",
            aw_token="ch_odrjuS7oAxJA6ZMVRcJUQd0g0rhkZWbc"
        ))
