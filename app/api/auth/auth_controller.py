import uuid
from fastapi import APIRouter, Query
from pydantic import EmailStr
from app.api.deps import CurrentUser, DB_Dep
from .auth_service import (
    sendOTPCode,
    handleLogin,
)
from .auth_dto import UserResponse, LoginRequest, OTPCodeRequest
from typing import Annotated

router = APIRouter(prefix="/auth", tags=["认证"])



@router.get("/sendOTPCode", summary="发送短信验证码")
async def send_otp_code(
    request: Annotated[OTPCodeRequest, Query()],
):
    return await sendOTPCode(request.email)




@router.post("/login", summary="登录")
async def login(request: LoginRequest, db: DB_Dep):
    return await handleLogin(db, request)



@router.get("/getUser", summary="获取当前用户", response_model=UserResponse)
async def getUsers(
    db: DB_Dep,
    user: CurrentUser
    ):
    return user

