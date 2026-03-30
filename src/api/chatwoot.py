import asyncio
import os
from loguru import logger
import requests
from dotenv import load_dotenv


class ChatWootAPI:

    def __init__(self, url, token, account_id, bot_id):
        self.url = url
        self.token = token
        self.account_id = account_id
        self.bot_id = bot_id

    async def create_new_message(self, conversation_id: int, message: str, content_type: str, items: list = None):
        url = f"{self.url}/accounts/{self.account_id}/conversations/{conversation_id}/messages"
        data = {
            "content": message,
            "content_type": content_type,
            "content_attributes": {
                "items": items
            }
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


async def main():
    chatwoot = ChatWootAPI(url=os.getenv("CHATWOOT_URL"),
                           token=os.getenv("CHATWOOT_TOKEN"),
                           account_id=os.getenv("CHATWOOT_ACCOUNT_ID"),
                           bot_id=os.getenv("CHATWOOT_BOT_ID"))
    result = await chatwoot.create_new_message(61, "Где мои кнопки?")
    print(result)


if __name__ == '__main__':
    asyncio.run(main())
