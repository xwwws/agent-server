from fastapi import APIRouter

from app.api.auth import auth_controller


api_router = APIRouter(
    prefix="/api/v1"
)


# 注册路由
api_router.include_router(auth_controller.router)

