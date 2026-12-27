from fastapi import FastAPI
from app.core.openai_config import create_async_openai
from app.core.redis import close_redis, init_redis

from app.core.database import BaseDB, engine


from contextlib import asynccontextmanager
# 导入模型，让 SQLAlchemy 发现模型
from app.api.router import api_router
from app.common.exceptions import register_exception_handlers
from app.tools.builtin.get_current_time import GetCurrentTimeTool
from app.tools.builtin.record_transaction import RecordTransactionTool
from app.tools.registry import ToolRegistry





@asynccontextmanager
async def lifespan(app: FastAPI):
    # 应用启动
    await init_redis()
    app.state.openai = await create_async_openai()
    registry = ToolRegistry()
    registry.register(GetCurrentTimeTool())
    registry.register(RecordTransactionTool())
    app.state.tool_registry = registry
    yield
    # 应用关闭
    await close_redis()
    await app.state.openai.close()
app = FastAPI(lifespan = lifespan)

# 全局异常处理：所有异常统一返回 {code, msg, data}
register_exception_handlers(app)

#  初始化database
BaseDB.metadata.create_all(bind=engine)



app.include_router(api_router)

