from fastapi import APIRouter

from .schema import LoginRequest
from .service import handleLogin

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", summary="登录")
async def login(userForm: LoginRequest):
    return await handleLogin(userForm)