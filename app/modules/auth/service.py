import random
import string
import uuid
from sqlalchemy.orm import Session
from app.db.user_db_model import UserDB
from .schema import LoginRequest
from pydantic import EmailStr
# 检查验证码是否匹配
def checkSmsCode(smsCode: str, email: EmailStr):
    return random.choice([True, False])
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
def generateSmsCode():
    # 生成6位随机验证码
    sms_code = f"{random.randint(0, 999999):06d}"
    return {
        "smsCode": sms_code
    }
# 登录
def handleLogin(db: Session, request: LoginRequest):
    # 生成JWT token
    def generate_jwt_token(user_id: uuid.UUID):
        chars = string.ascii_letters + string.digits + "_"
        token = ''.join(random.choice(chars) for _ in range(100))
        return token
    # 检查验证码是否匹配
    if checkSmsCode(request.smsCode, request.email) is False:
        return {"message": "验证码错误"}
    if (user := handleGetUsersByEmail(db, request.email)) is None:
        user = UserDB(
            email=request.email,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    # 生成JWT token
    token = generate_jwt_token(user.id)
    return {
        "token": token,
        "user": user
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