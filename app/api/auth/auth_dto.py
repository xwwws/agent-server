from pydantic import BaseModel, EmailStr, ConfigDict, Field
import uuid
from datetime import datetime
from fastapi import Query


class UserResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    status: int
    created_at: datetime
    model_config=ConfigDict(
        from_attributes=True
    )


class LoginRequest(BaseModel):
    email: EmailStr = Field(description="用户邮箱")
    otpCode: str = Field(min_length=6, max_length=6, description="短信验证码")


class LoginResponse(BaseModel):
    token: str
    jti: uuid.UUID
    user: UserResponse


class OTPCodeRequest(BaseModel):
    email: EmailStr = Field(description="用户邮箱")

