from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.core.redis import RedisHelper

router = APIRouter(prefix="/redis_test", tags=["测试redis"])


@router.post("/redis", summary="写入redis数据")
async def set_redis(
    key: Annotated[str, Query()], 
    value: Annotated[str, Query()],
    expire: Annotated[int, Query()] = 0,

):
    await RedisHelper.set(key, value, expire= None if expire == 0 else expire )
    return {"msg": f"{key}:{value}已存入redis"}



@router.get("/redis/{redis_key}", summary="获取redis数据")
async def get_redis(redis_key: Annotated[str, Path()]):
    
    return {"msg": f"{redis_key}:{await RedisHelper.get(redis_key)}"}



@router.delete("/redis/{redis_key}", summary="删除redis数据")
async def remove_redis(redis_key: Annotated[str, Path()]):
    deleted = await RedisHelper.remove(redis_key)
    return {"msg": f"{redis_key} 已删除", "deleted": deleted}
