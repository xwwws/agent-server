from fastapi import FastAPI
from app.core.redis import close_redis, init_redis
from app.modules.auth.route import router as auth_router
from app.modules.redis_test.route import router as redis_router
from app.modules.testout.route import router as testout_router

from app.core.database import BaseDB, engine


from contextlib import asynccontextmanager
# 导入模型，让 SQLAlchemy 发现模型
from app.db.user_db_model import UserDB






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




# 注册路由
app.include_router(redis_router)
app.include_router(auth_router)
app.include_router(testout_router)



