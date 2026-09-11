import asyncio
from typing import Dict, Any, List
import requests

from src.config import AI_WORKSTATION_URL, AI_WORKSTATION_TOKEN


class WorkstationAPI:

    def __init__(self):
        self.url = AI_WORKSTATION_URL
        self.token = AI_WORKSTATION_TOKEN

    async def send_message(self, message: str, external_token: str, conversation_id : int, history:List[dict] = None):
        response = requests.post(url=f"{self.url}/generate/answer",
                                 json={
                                      "external_token": external_token,
                                      "question": message,
                                      "history": history if history is not None else None,
                                      "data": {
                                        "conversation_id": conversation_id
                                      }
                                    })
        print(response.text)
        data = response.json()

        result = {
            "text": data.get("answer", ""),
            "conversation_id": data['data']['conversation_id'],
            "need_operator": data['data'].get("need_operator", False)
        }


        return result
