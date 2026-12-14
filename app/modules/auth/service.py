import random
import string
import uuid
from sqlalchemy.orm import Session
from app.core.config import config
from app.core.redis import RedisHelper
from app.core.security import createUserToken
from app.db.user_db_model import UserDB
from .schema import LoginRequest
from pydantic import EmailStr


# 检查验证码是否匹配
# 获取所有用户
def handleGetUsers(db: Session):
    users = db.query(UserDB).all()
    return users


# 根据邮箱获取用户
def handleGetUsersByEmail(db: Session, email: EmailStr):
    # 根据id查询用户
    user = db.query(UserDB).filter(UserDB.email == email).first()
    return user


# 生成短信验证码
def _generateOTP(lenth: int = 6):
    # 生成6位随机验证码
    otpCode = f"{random.randint(0, 999999):06d}"
    return otpCode


async def sendOTPCode(email: EmailStr):
    otpCode = _generateOTP()
    redisKey = f"auth:email:{email}"
    hasEmailKey = await RedisHelper.exists(redisKey)
    if hasEmailKey:
        return {"msg": "请勿频发发送验证码"}
    else:
        await RedisHelper.set(redisKey, otpCode, 300)
        return {
            "message": "ok",
            "data": {
                "verificationCode": otpCode,
            },
        }


# 登录
async def handleLogin(db: Session, request: LoginRequest):
    otpCode = await RedisHelper.get(f"auth:email:{request.email}")
    if otpCode != request.otpCode:
        return {"msg": "验证码错误"}
    if (user := handleGetUsersByEmail(db, request.email)) is None:
        user = UserDB(
            email=request.email,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    # 生成JWT token
    token, jti = createUserToken(user.id)
    # redis 记录登录信息token
    await RedisHelper.set(f"auth:userToken:{user.id}", token, config.JWT_TOKEN_EXPORES_SEC)
    # 删除redis 验证码
    await RedisHelper.remove(f"auth:email:{request.email}")
    return {
        "token": token,
        "user": user,
        "jti": jti
    }


# 删除用户(物理删除)
def handleDeleteUserTruth(db: Session, user_id: uuid.UUID):
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if user is None:
        return {"message": "用户不存在"}
    db.delete(user)
    db.commit()
    return {"message": "用户删除成功"}


def handleDeleteUserSoft(db: Session, user_id: uuid.UUID):
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if user is None:
        return {"message": "用户不存在"}
    user.status = 0
    db.commit()
    return {"message": "用户软删除成功"}
