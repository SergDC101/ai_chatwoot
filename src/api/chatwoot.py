from loguru import logger
import requests

from src.config import CHATWOOT_URL, CHATWOOT_TOKEN, CHATWOOT_ACCOUNT_ID, CHATWOOT_BOT_ID


class ChatWootAPI:

    def __init__(self):
        self.url = CHATWOOT_URL
        self.token = CHATWOOT_TOKEN
        self.account_id = CHATWOOT_ACCOUNT_ID
        self.bot_id = CHATWOOT_BOT_ID

    async def create_new_message(self, conversation_id: int, message: str):
        url = f"{self.url}/accounts/{self.account_id}/conversations/{conversation_id}/messages"
        data = {
            "content": message,
        }
        print(data)
        headers = {"api_access_token": self.token}

        response = requests.post(url=url, json=data, headers=headers)
        print(response.text)
        return response.status_code

    async def get_history(self, conversation_id: int, limit: int = 6):
        url = f"{self.url}/accounts/{self.account_id}/conversations/{conversation_id}/messages"
        headers = {"api_access_token": self.token}

        response = requests.get(url=url, headers=headers)

        chat_history = response.json()
        client_id = chat_history['meta']['contact']['id']
        bot_id = self.bot_id

        history = []

        for message in chat_history['payload']:
            if message["message_type"] == 0:
                text = message["content"]
                history.append(f"Клиент: '{text}'")
            elif message["message_type"] == 1:
                text = message["content"]
                history.append(f"ИИ-ассистент: '{text}'")

        history = history[-limit:]

        output_string = ""
        for dialog in history:
            output_string += dialog + "\n"

        logger.info(f"История диалога: {output_string}")
        return output_string

    async def start_operator(self, conversation_id: int, assignee_id: int = 18):
        url = f"{self.url}/accounts/{self.account_id}/conversations/{conversation_id}/assignments"

        data = {"assignee_id": assignee_id}
        headers = {"api_access_token": self.token}

        response = requests.post(url=url, json=data, headers=headers)

        return response.status_code

    async def get_token(self, inbox_id: int):
        url = f"{self.url}/accounts/{self.account_id}/inboxes/{inbox_id}"
        headers = {"api_access_token": self.token}

        response = requests.get(url=url, headers=headers)

        return response.json()['website_token']

    async def change_typing_status(self, conversation_id: int, status: bool):
        url = f"{self.url}/accounts/{self.account_id}/conversations/{conversation_id}/toggle_typing_status"

        headers = {"api_access_token": self.token}
        response = requests.post(url=url, headers=headers, json={
            "typing_status": "on" if status is True else "off",
            "is_private": False
        })

        return response.status_code

