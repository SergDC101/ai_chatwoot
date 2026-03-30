import os

import requests

def send_telegram_message(message: str):
    """
    Отправка сообщения в Telegram
    """
    url = f"https://api.telegram.org/bot{os.getenv("TELEGRAM_BOT_TOKEN")}/sendMessage"
    data = {
        "chat_id": os.getenv("TELEGRAM_CHAT_ID"),
        "text": message,
        # "parse_mode": "Markdown"
    }

    response = requests.post(url, data=data)
    return response.json()
