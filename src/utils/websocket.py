import asyncio
import json
import websockets
from typing import Dict, Any


class WebSocketClient:
    """Клиент для получения ответов через WebSocket"""

    def __init__(self, ws_url: str = "ws://192.168.100.118:6001"):
        self.ws_url = ws_url.rstrip('/')
        self.websocket = None
        self.conversation_id = None

    async def connect(self, conversation_id: str):
        """Подключается к WebSocket"""
        self.conversation_id = conversation_id
        url = f"{self.ws_url}/chat?conversation_id={conversation_id}"
        self.websocket = await websockets.connect(url)
        print(f"✅ WebSocket подключен для {conversation_id}")

    async def receive_first_response(self, timeout: int = 30) -> Dict[str, Any]:
        """Получает первый ответ от ассистента и сразу закрывает соединение"""
        if not self.websocket:
            raise Exception("WebSocket not connected")

        try:
            # Ждем первый ответ
            response = await asyncio.wait_for(self.websocket.recv(), timeout=timeout)
            parsed_data = json.loads(response)
            print(f"📨 Получен первый ответ из WebSocket: {parsed_data}")

            # Ищем структуру с полями text, variables, need_operator
            if isinstance(parsed_data, dict):
                # Прямая структура
                if 'text' in parsed_data:
                    return parsed_data

                # Если ответ в поле content
                if 'content' in parsed_data:
                    content = parsed_data['content']
                    try:
                        if isinstance(content, str):
                            content_parsed = json.loads(content)
                            if 'text' in content_parsed:
                                return content_parsed
                    except:
                        pass

                    return {
                        'text': content,
                        'variables': [],
                        'need_operator': False
                    }

            return parsed_data

        except asyncio.TimeoutError:
            raise Exception("Timeout waiting for AI response")
        finally:
            # Закрываем соединение после получения первого ответа
            await self.close()

    async def close(self):
        """Закрывает соединение"""
        if self.websocket:
            await self.websocket.close()
            self.websocket = None
            print(f"🔌 WebSocket закрыт для {self.conversation_id}")