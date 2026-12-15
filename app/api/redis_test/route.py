from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.core.redis import RedisHelper

router = APIRouter(prefix="/redis_test", tags=["测试redis"])


def _ttl(expire: int) -> int | None:
    """0 表示永不过期。"""
    return None if expire == 0 else expire


# ---------- 老路径，保留兼容 ----------

@router.post("/redis", summary="[兼容] 写入redis数据")
async def set_redis(
    key: Annotated[str, Query()],
    value: Annotated[str, Query()],
    expire: Annotated[int, Query()] = 0,
):
    await RedisHelper.set(key, value, expire=_ttl(expire))
    return {"msg": f"{key}:{value}已存入redis"}


@router.get("/redis/{redis_key}", summary="[兼容] 获取redis数据")
async def get_redis(redis_key: Annotated[str, Path()]):
    return {"msg": f"{redis_key}:{await RedisHelper.get(redis_key)}"}


@router.delete("/redis/{redis_key}", summary="[兼容] 删除redis数据")
async def remove_redis(redis_key: Annotated[str, Path()]):
    deleted = await RedisHelper.remove(redis_key)
    return {"msg": f"{redis_key} 已删除", "deleted": deleted}


# ---------- KV / 字符串 ----------

@router.post("/kv/set", summary="[KV] 写入")
async def kv_set(
    key: Annotated[str, Query()],
    value: Annotated[str, Query()],
    expire: Annotated[int, Query()] = 0,
):
    result = await RedisHelper.set(key, value, expire=_ttl(expire))
    return {"key": key, "result": result}


@router.get("/kv/get/{key}", summary="[KV] 读取")
async def kv_get(key: Annotated[str, Path()]):
    return {"key": key, "value": await RedisHelper.get(key)}


@router.delete("/kv/{key}", summary="[KV] 删除")
async def kv_delete(key: Annotated[str, Path()]):
    return {"key": key, "deleted": await RedisHelper.remove(key)}


@router.post("/kv/setex", summary="[KV] 写入并设置过期时间")
async def kv_setex(
    key: Annotated[str, Query()],
    value: Annotated[str, Query()],
    expire: Annotated[int, Query()],
):
    result = await RedisHelper.setex(key, value, expire)
    return {"key": key, "expire": expire, "result": result}


@router.post("/kv/setnx", summary="[KV] 仅不存在时写入")
async def kv_setnx(
    key: Annotated[str, Query()],
    value: Annotated[str, Query()],
    expire: Annotated[int, Query()] = 0,
):
    return {"key": key, "written": await RedisHelper.setnx(key, value, _ttl(expire))}


@router.get("/kv/mget", summary="[KV] 批量读取")
async def kv_mget(keys: Annotated[list[str], Query()]):
    return {"values": await RedisHelper.mget(*keys)}


@router.post("/kv/mset", summary="[KV] 批量写入")
async def kv_mset(payload: dict[str, str]):
    result = await RedisHelper.mset(payload)
    return {"written": list(payload.keys()), "result": result}


@router.get("/kv/exists", summary="[KV] 判断 key 是否存在")
async def kv_exists(keys: Annotated[list[str], Query()]):
    return {"exists": await RedisHelper.exists(*keys)}


@router.put("/kv/expire", summary="[KV] 设置过期时间")
async def kv_expire(
    key: Annotated[str, Query()],
    seconds: Annotated[int, Query()],
):
    return {"key": key, "ok": await RedisHelper.expire(key, seconds)}


@router.get("/kv/ttl/{key}", summary="[KV] 剩余过期秒数")
async def kv_ttl(key: Annotated[str, Path()]):
    return {"key": key, "ttl": await RedisHelper.ttl(key)}


@router.post("/kv/incr", summary="[KV] 自增")
async def kv_incr(
    key: Annotated[str, Query()],
    amount: Annotated[int, Query()] = 1,
):
    return {"key": key, "value": await RedisHelper.incr(key, amount)}


@router.post("/kv/decr", summary="[KV] 自减")
async def kv_decr(
    key: Annotated[str, Query()],
    amount: Annotated[int, Query()] = 1,
):
    return {"key": key, "value": await RedisHelper.decr(key, amount)}


# ---------- Hash ----------

@router.post("/hash/set", summary="[Hash] 设置 field")
async def hash_set(
    key: Annotated[str, Query()],
    field: Annotated[str, Query()],
    value: Annotated[str, Query()],
):
    return {"key": key, "field": field, "added": await RedisHelper.hset(key, field, value)}


@router.get("/hash/get", summary="[Hash] 读取 field")
async def hash_get(
    key: Annotated[str, Query()],
    field: Annotated[str, Query()],
):
    return {"key": key, "field": field, "value": await RedisHelper.hget(key, field)}


@router.get("/hash/all/{key}", summary="[Hash] 读取全部")
async def hash_all(key: Annotated[str, Path()]):
    return {"key": key, "data": await RedisHelper.hgetall(key)}


@router.delete("/hash/del", summary="[Hash] 删除 field")
async def hash_del(
    key: Annotated[str, Query()],
    fields: Annotated[list[str], Query()],
):
    return {"key": key, "deleted": await RedisHelper.hdel(key, *fields)}


@router.get("/hash/exists", summary="[Hash] 判断 field 是否存在")
async def hash_exists(
    key: Annotated[str, Query()],
    field: Annotated[str, Query()],
):
    return {"key": key, "field": field, "exists": await RedisHelper.hexists(key, field)}


# ---------- ZSet ----------

@router.post("/zset/add", summary="[ZSet] 按 score 添加成员")
async def zset_add(
    key: Annotated[str, Query()],
    member: Annotated[str, Query()],
    score: Annotated[float, Query()],
):
    return {"key": key, "added": await RedisHelper.zadd(key, {member: score})}


@router.get("/zset/range", summary="[ZSet] 按 score 取成员")
async def zset_range(
    key: Annotated[str, Query()],
    start: Annotated[int, Query()] = 0,
    end: Annotated[int, Query()] = -1,
    reverse: Annotated[bool, Query()] = False,
):
    func = RedisHelper.zrevrange if reverse else RedisHelper.zrange
    return {"key": key, "members": await func(key, start, end)}


@router.delete("/zset/rem", summary="[ZSet] 删除成员")
async def zset_rem(
    key: Annotated[str, Query()],
    member: Annotated[str, Query()],
):
    return {"key": key, "deleted": await RedisHelper.zrem(key, member)}


@router.get("/zset/card/{key}", summary="[ZSet] 成员数量")
async def zset_card(key: Annotated[str, Path()]):
    return {"key": key, "count": await RedisHelper.zcard(key)}


@router.get("/zset/score", summary="[ZSet] 取成员 score")
async def zset_score(
    key: Annotated[str, Query()],
    member: Annotated[str, Query()],
):
    return {"key": key, "member": member, "score": await RedisHelper.zscore(key, member)}


# ---------- List ----------

@router.post("/list/push", summary="[List] 推入元素")
async def list_push(
    key: Annotated[str, Query()],
    values: Annotated[list[str], Query()],
    left: Annotated[bool, Query()] = True,
    expire: Annotated[int, Query()] = 0,
):
    func = RedisHelper.lpush if left else RedisHelper.rpush
    return {"key": key, "length": await func(key, *values, expire=_ttl(expire))}


@router.get("/list/range", summary="[List] 取区间元素")
async def list_range(
    key: Annotated[str, Query()],
    start: Annotated[int, Query()] = 0,
    end: Annotated[int, Query()] = -1,
):
    return {"key": key, "items": await RedisHelper.lrange(key, start, end)}


@router.delete("/list/pop", summary="[List] 弹出元素")
async def list_pop(
    key: Annotated[str, Query()],
    left: Annotated[bool, Query()] = True,
    count: Annotated[int, Query()] = 1,
):
    func = RedisHelper.lpop if left else RedisHelper.rpop
    return {"key": key, "popped": await func(key, count)}


@router.get("/list/len/{key}", summary="[List] 长度")
async def list_len(key: Annotated[str, Path()]):
    return {"key": key, "length": await RedisHelper.llen(key)}


# ---------- Set ----------

@router.post("/set/add", summary="[Set] 添加成员")
async def set_add(
    key: Annotated[str, Query()],
    members: Annotated[list[str], Query()],
    expire: Annotated[int, Query()] = 0,
):
    return {"key": key, "added": await RedisHelper.sadd(key, *members, expire=_ttl(expire))}


@router.get("/set/members/{key}", summary="[Set] 取全部成员")
async def set_members(key: Annotated[str, Path()]):
    return {"key": key, "members": await RedisHelper.smembers(key)}


@router.get("/set/exists", summary="[Set] 判断成员是否存在")
async def set_exists(
    key: Annotated[str, Query()],
    member: Annotated[str, Query()],
):
    return {"key": key, "member": member, "exists": await RedisHelper.sismember(key, member)}


@router.get("/set/card/{key}", summary="[Set] 成员数量")
async def set_card(key: Annotated[str, Path()]):
    return {"key": key, "count": await RedisHelper.scard(key)}


@router.delete("/set/rem", summary="[Set] 删除成员")
async def set_rem(
    key: Annotated[str, Query()],
    members: Annotated[list[str], Query()],
):
    return {"key": key, "deleted": await RedisHelper.srem(key, *members)}


@router.delete("/set/pop", summary="[Set] 随机弹出")
async def set_pop(
    key: Annotated[str, Query()],
    count: Annotated[int, Query()] = 1,
):
    return {"key": key, "popped": await RedisHelper.spop(key, count)}
