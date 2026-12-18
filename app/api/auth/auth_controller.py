import uuid
from fastapi import APIRouter, Query
from pydantic import EmailStr
from app.api.deps import CurrentUser, DB_Dep
from app.common.response import ApiResponse, success
from app.api.auth.auth_service import (
    sendOTPCode,
    handleLogin,
)
from app.api.auth.auth_dto import UserResponse, LoginRequest, LoginResponse, OTPCodeRequest
from typing import Annotated

router = APIRouter(prefix="/auth", tags=["认证"])



@router.get("/sendOTPCode", summary="发送短信验证码", response_model=ApiResponse[str])
async def send_otp_code(
    request: Annotated[OTPCodeRequest, Query()],
):
    otpCode = await sendOTPCode(request.email)
    return success(otpCode)




@router.post("/login", summary="登录", response_model=ApiResponse[LoginResponse])
async def login(request: LoginRequest, db: DB_Dep):
    result = await handleLogin(db, request)
    return success(LoginResponse.model_validate(result))



@router.get("/getUser", summary="获取当前用户", response_model=ApiResponse[UserResponse])
async def getUsers(
    db: DB_Dep,
    user: CurrentUser
    ):
    return success(user)
