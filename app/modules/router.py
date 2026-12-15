from fastapi import APIRouter

from app.modules.auth.route import router as auth_router
from app.modules.redis_test.route import router as redis_router
from app.modules.testout.route import router as testout_router


api_router = APIRouter(
    prefix="/api/v1"
)


# 注册路由
api_router.include_router(auth_router)
# api_router.include_router(redis_router)
# api_router.include_router(testout_router)

