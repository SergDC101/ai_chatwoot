import asyncio

import requests


async def auth(login: str, password: str) -> str:
    pass


async def request_ai(message: str, token: str):
    url = "http://192.168.100.118:8000/api/cabinet/ai-chat"
    json = {
        "department_id": 8,
        "message": message
    }
    headers = {"authorization": "Bearer 3|yPxH7QyjpmgVjn0fzGef7GArPPkeb6fpJZTlFBlp5ec38faa"}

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


if __name__ == '__main__':
    asyncio.run(request_ai("что такое распредели?", "rest"))
