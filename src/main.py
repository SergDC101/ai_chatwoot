from dotenv import load_dotenv
from fastapi import FastAPI
import uvicorn
from starlette.middleware.cors import CORSMiddleware

from src.auth.router import router as auth_router
from src.webhook import router as webhook_router
from src.permission.router import router as permission_router

app = FastAPI()

load_dotenv()

all_routers = [
    auth_router,
    webhook_router,
    permission_router
]

for router in all_routers:
    app.include_router(router)

origins = [
    "http://192.168.100.118:8000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS", "DELETE", "PATCH", "PUT"],
    allow_headers=["Content-Type", "Set-Cookie", "Access-Control-Allow-Headers", "Access-Control-Allow-Origin", "Authorization"]
)


if __name__ == '__main__':
    uvicorn.run("main:app", host="0.0.0.0", port=3002, reload=True)
