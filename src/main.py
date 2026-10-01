from dotenv import load_dotenv
from fastapi import FastAPI
import uvicorn

from src.auth.router import router as auth_router
from src.handlers import lifespan
from src.webhook.router import router as webhook_router
from src.permission.router import router as permission_router

app = FastAPI(title="Ai Chatwoot", lifespan=lifespan)

load_dotenv()

all_routers = [
    auth_router,
    webhook_router,
    permission_router
]

for router in all_routers:
    app.include_router(router)




if __name__ == '__main__':
    uvicorn.run("main:app", host="0.0.0.0", port=3002, reload=True)
