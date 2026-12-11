from fastapi import FastAPI
from app.modules.auth.route import router as auth_router

from app.core.database import BaseDB, engine


# 导入模型，让 SQLAlchemy 发现模型
from app.db.user_db_model import UserDB

app = FastAPI()

#  初始化database
BaseDB.metadata.create_all(bind=engine)




# 注册路由
app.include_router(auth_router)
