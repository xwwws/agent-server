import uuid
from fastapi import APIRouter, Query
from pydantic import EmailStr
from app.api.deps import CurrentUser, DB_Dep
from .auth_service import (
    sendOTPCode,
    handleLogin,
    handleGetUsersByEmail,
    handleDeleteUserTruth,
    handleDeleteUserSoft,
)
from .auth_dto import UserResponse, LoginRequest, OTPCodeRequest
from typing import Annotated

router = APIRouter(prefix="/auth", tags=["认证"])


@router.get("/getUsers", summary="获取所有用户", response_model=UserResponse)
async def getUsers(
    db: DB_Dep,
    user: CurrentUser
    ):
    return user


@router.get("/getUser", summary="根据邮箱获取用户", response_model=UserResponse)
async def getUserByEmail(
    email: Annotated[EmailStr, Query()], db: DB_Dep
):
    return handleGetUsersByEmail(db, email)


@router.post("/login", summary="登录")
async def login(request: LoginRequest, db: DB_Dep):
    return await handleLogin(db, request)


@router.get("/sendOTPCode", summary="发送短信验证码")
async def send_otp_code(
    request: Annotated[OTPCodeRequest, Query()],
):
    return await sendOTPCode(request.email)


@router.delete("/delUserTruth", summary="删除用户(物理删除)")
async def deleteUserTrhth(
    user_id: Annotated[uuid.UUID, Query()], db: DB_Dep
):
    return handleDeleteUserTruth(db, user_id)


@router.delete("/delUserSoft", summary="删除用户(软删除)")
async def deleteUserSoft(
    user_id: Annotated[uuid.UUID, Query()], db: DB_Dep
):
    return handleDeleteUserSoft(db, user_id)
