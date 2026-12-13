from datetime import datetime, timedelta, timezone
import uuid

import jwt

from app.core.config import config



def create_jwt_access_token(userId:uuid.UUID):
    now = datetime.now(timezone.utc)
    jti = uuid.uuid4
    #  构建jwt载体
    payload = {
        # 载体内容
        "sub": str(userId),
        # jwt id
        "jti": str(jti),
        #  签发时间
        "ita": int(now.timestamp()),
        # 过期时间
        "exp": int((now+ timedelta(days=config.JWT_EXPORES_DAYS)).timestamp())
    }
    token = jwt.encode(
        payload,
        config.JWT_SECRET_KEY,
        config.JWT_ALGORITHM
    )
    print(token, jti)
    return (token, jti)