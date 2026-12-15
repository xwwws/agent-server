from fastapi import FastAPI
from app.core.redis import close_redis, init_redis

from app.core.database import BaseDB, engine


from contextlib import asynccontextmanager
# 导入模型，让 SQLAlchemy 发现模型
from app.db.user_db_model import UserDB
from app.modules.router import api_router





@asynccontextmanager
async def lifespan(app: FastAPI):
    # 应用启动
    await init_redis()
    yield
    # 应用关闭
    await close_redis()
app = FastAPI(lifespan = lifespan)

#  初始化database
BaseDB.metadata.create_all(bind=engine)



app.include_router(api_router)

