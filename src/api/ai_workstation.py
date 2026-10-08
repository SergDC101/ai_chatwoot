import asyncio
from typing import Dict, Any, List
import requests

from src.config import AI_WORKSTATION_URL, AI_WORKSTATION_TOKEN, RABBITMQ_QUEUE_REPLY


class WorkstationAPI:

    def __init__(self):
        self.url = AI_WORKSTATION_URL
        self.token = AI_WORKSTATION_TOKEN

    async def send_message(self, message: str,
                           external_token: str,
                           conversation_id : int,
                           history:List[dict] = None,
                           **kwargs
                           ):
        data = kwargs
        data['conversation_id'] = conversation_id
        response = requests.post(url=f"{self.url}/generate/answer",
                                 json={
                                      "external_token": external_token,
                                      "question": message,
                                      "history": history if history is not None else None,
                                      "data": data,
                                     "reply_to": RABBITMQ_QUEUE_REPLY
                                    },
                                 headers={"Authorization": self.token})
        print(response.text)
        data = response.json()

        return data
