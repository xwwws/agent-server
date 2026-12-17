from fastapi import APIRouter

from app.api.auth import auth_controller
from app.api.chat import chat_conterller
from app.api.conversation import conversation_controller
from app.api.message import message_contorller


api_router = APIRouter(
    prefix="/api"
)

# 注册路由
api_router.include_router(auth_controller.router)
api_router.include_router(conversation_controller.router)
api_router.include_router(message_contorller.router)
api_router.include_router(chat_conterller.router)

