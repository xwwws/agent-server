import json
from typing import cast

from app.core.config import config


import redis.asyncio as redis
from redis.typing import EncodableT

redis_client = redis.Redis(
    host=config.REDIS_HOST,
    port=config.REDIS_PORT,
    db=config.REDIS_DB,
    password=config.REDIS_PASSWORD,
    decode_responses=True,
    socket_connect_timeout=5,
    socket_timeout=5,
    health_check_interval=30,
)


async def init_redis():
    """检查 Redis 连接"""
    await redis_client.ping()
    print("Redis 连接成功")


async def close_redis():
    """关闭 Redis 连接"""
    await redis_client.aclose()
    print("Redis 连接已关闭")


# 序列化标记：带这个前缀的值在读取时会被还原成 Python 对象
JSON_PREFIX = "json:"


def _encode(value: object) -> EncodableT:
    """dict / list / tuple / set 转 JSON 并加前缀，其余类型原样返回。

    redis-py 的命令参数要求是 EncodableT，这里显式标注，避免 mset/set 等
    调用点被推断成 object 而触发 Pylance 报错。
    """
    if isinstance(value, (dict, list, tuple, set)):
        if isinstance(value, set):
            value = list(value)
        return JSON_PREFIX + json.dumps(value, ensure_ascii=False)
    return cast(EncodableT, value)


def _decode(data):
    """带 json: 前缀的字符串按 JSON 还原，解析失败按原文返回。"""
    if isinstance(data, str) and data.startswith(JSON_PREFIX):
        try:
            return json.loads(data[len(JSON_PREFIX):])
        except json.JSONDecodeError:
            return data
    return data


class RedisHelper:
    """Redis 常用命令的异步封装。value 自动 JSON 序列化，hash field 与 zset member 原样存储。"""

    # ---------- 字符串 / KV ----------

    @staticmethod
    async def set(key: str, value, expire: int | None = None):
        """写入，expire 单位为秒，None 表示永不过期。"""
        return await redis_client.set(key, _encode(value), ex=expire)

    @staticmethod
    async def get(key: str):
        """读取并自动还原 JSON 值。"""
        return _decode(await redis_client.get(key))

    @staticmethod
    async def setex(key: str, value, expire: int):
        """带过期时间写入，用于验证码、一次性令牌等。"""
        return await redis_client.setex(key, expire, _encode(value))

    @staticmethod
    async def setnx(key: str, value, expire: int | None = None) -> bool:
        """仅当 key 不存在时写入，可选过期时间；写入失败返回 False。"""
        return bool(await redis_client.set(key, _encode(value), ex=expire, nx=True))

    @staticmethod
    async def mget(*keys: str) -> list:
        """批量读取，减少网络往返。"""
        if not keys:
            return []
        return [_decode(value) for value in await redis_client.mget(*keys)]

    @staticmethod
    async def mset(mapping: dict[str, object]):
        """批量写入，不支持 TTL。"""
        return await redis_client.mset({key: _encode(value) for key, value in mapping.items()})

    @staticmethod
    async def remove(*keys: str) -> int:
        """删除一个或多个 key，返回实际删除的数量；无 key 时返回 0。"""
        if not keys:
            return 0
        return await redis_client.delete(*keys)

    # ---------- 存在性 / 过期 / 计数 ----------

    @staticmethod
    async def exists(*keys: str) -> int:
        """返回存在的 key 数量。"""
        if not keys:
            return 0
        return await redis_client.exists(*keys)

    @staticmethod
    async def expire(key: str, seconds: int) -> bool:
        """给已有 key 设置过期时间。"""
        return await redis_client.expire(key, seconds)

    @staticmethod
    async def ttl(key: str) -> int:
        """剩余过期秒数：-2 表示 key 不存在，-1 表示永不过期。"""
        return await redis_client.ttl(key)

    @staticmethod
    async def incr(key: str, amount: int = 1) -> int:
        """自增，配合 expire 做限流计数。"""
        return await redis_client.incr(key, amount)

    @staticmethod
    async def decr(key: str, amount: int = 1) -> int:
        """自减，返回递减后的值；key 不存在时按 0 起算。"""
        return await redis_client.decr(key, amount)

    # ---------- Hash：会话列表缓存 ----------

    @staticmethod
    async def hset(key: str, field: str, value):
        """设置 hash 中单个 field 的值，value 自动 JSON 序列化；返回新增 field 数。"""
        return await redis_client.hset(key, field, _encode(value))

    @staticmethod
    async def hget(key: str, field: str):
        """读取 hash 中单个 field 的值并还原 JSON；field 不存在返回 None。"""
        return _decode(await redis_client.hget(key, field))

    @staticmethod
    async def hgetall(key: str) -> dict:
        """取回整个 hash，value 自动还原。"""
        data = await redis_client.hgetall(key)
        return {field: _decode(value) for field, value in data.items()}

    @staticmethod
    async def hdel(key: str, *fields: str) -> int:
        """删除 hash 中一个或多个 field，返回实际删除数；无 field 时返回 0。"""
        if not fields:
            return 0
        return await redis_client.hdel(key, *fields)

    @staticmethod
    async def hexists(key: str, field: str) -> bool:
        """判断 hash 中 field 是否存在。"""
        return await redis_client.hexists(key, field)

    # ---------- ZSet：消息时间线 ----------

    @staticmethod
    async def zadd(key: str, mapping: dict[str, float]) -> int:
        """按 score 写入成员，mapping 为 {member: score}。

        redis-py 的类型标注含 int | float | None（兼容 incr 模式），
        本封装不暴露 incr，实际只会返回新增成员数，故转 int。
        """
        result = await redis_client.zadd(key, mapping)
        return int(result or 0)

    @staticmethod
    async def zrange(key: str, start: int = 0, end: int = -1) -> list[str]:
        """按 score 升序取成员。未启用 withscores，返回值必为 list[str]。"""
        return cast(list[str], await redis_client.zrange(key, start, end))

    @staticmethod
    async def zrevrange(key: str, start: int = 0, end: int = -1) -> list[str]:
        """按 score 降序取成员，最新消息在前。未启用 withscores，返回值必为 list[str]。"""
        return cast(list[str], await redis_client.zrevrange(key, start, end))

    @staticmethod
    async def zrem(key: str, *members: str) -> int:
        """删除有序集合中一个或多个成员，返回实际删除数；无成员时返回 0。"""
        if not members:
            return 0
        return await redis_client.zrem(key, *members)

    @staticmethod
    async def zcard(key: str) -> int:
        """成员数量。"""
        return await redis_client.zcard(key)

    @staticmethod
    async def zscore(key: str, member: str):
        """取成员 score，不存在返回 None。"""
        return await redis_client.zscore(key, member)

    # ---------- List：消息队列 / 最新列表 ----------

    @staticmethod
    async def lpush(key: str, *values: object, expire: int | None = None) -> int:
        """从左侧推入元素（后进先出），返回列表长度；expire 单位为秒。"""
        if not values:
            return await redis_client.llen(key)
        result = await redis_client.lpush(key, *[_encode(value) for value in values])
        if expire is not None:
            await redis_client.expire(key, expire)
        return result

    @staticmethod
    async def rpush(key: str, *values: object, expire: int | None = None) -> int:
        """从右侧推入元素（先进先出），返回列表长度；expire 单位为秒。"""
        if not values:
            return await redis_client.llen(key)
        result = await redis_client.rpush(key, *[_encode(value) for value in values])
        if expire is not None:
            await redis_client.expire(key, expire)
        return result

    @staticmethod
    async def lpop(key: str, count: int = 1):
        """从左侧弹出。count=1 返回单个值，count>1 返回列表；空列表返回 None / []。"""
        if count == 1:
            data = await redis_client.lpop(key)
            return _decode(data) if data is not None else None
        data = await redis_client.lpop(key, count)
        return [_decode(value) for value in data] if data else []

    @staticmethod
    async def rpop(key: str, count: int = 1):
        """从右侧弹出。count=1 返回单个值，count>1 返回列表；空列表返回 None / []。"""
        if count == 1:
            data = await redis_client.rpop(key)
            return _decode(data) if data is not None else None
        data = await redis_client.rpop(key, count)
        return [_decode(value) for value in data] if data else []

    @staticmethod
    async def lrange(key: str, start: int = 0, end: int = -1) -> list:
        """取区间元素（含两端），值自动还原 JSON；列表不存在返回空列表。"""
        return [_decode(value) for value in await redis_client.lrange(key, start, end)]

    @staticmethod
    async def llen(key: str) -> int:
        """列表长度；key 不存在时返回 0。"""
        return await redis_client.llen(key)

    # ---------- Set：去重 / 标签 / 集合运算 ----------

    @staticmethod
    async def sadd(key: str, *members: object, expire: int | None = None) -> int:
        """添加成员（自动去重），返回新增成员数；expire 单位为秒。"""
        if not members:
            return 0
        result = await redis_client.sadd(key, *[_encode(member) for member in members])
        if expire is not None:
            await redis_client.expire(key, expire)
        return result

    @staticmethod
    async def srem(key: str, *members: object) -> int:
        """删除成员，返回实际删除数；无成员时返回 0。"""
        if not members:
            return 0
        return await redis_client.srem(key, *[_encode(member) for member in members])

    @staticmethod
    async def smembers(key: str) -> list:
        """取全部成员，值自动还原 JSON；集合不存在返回空列表。

        返回 list 而不是 set：JSON 成员可能还原成 dict / list 等不可哈希对象，
        放进 Python set 会报错。Redis 侧已保证成员不重复。
        """
        return [_decode(member) for member in await redis_client.smembers(key)]

    @staticmethod
    async def sismember(key: str, member: object) -> bool:
        """判断成员是否存在。"""
        return bool(await redis_client.sismember(key, _encode(member))) # type: ignore

    @staticmethod
    async def scard(key: str) -> int:
        """成员数量；key 不存在时返回 0。"""
        return await redis_client.scard(key)

    @staticmethod
    async def spop(key: str, count: int = 1):
        """随机弹出。count=1 返回单个值，count>1 返回列表；空集合返回 None / []。"""
        if count == 1:
            data = await redis_client.spop(key, 1)
            return _decode(data[0]) if data else None # type: ignore
        data = await redis_client.spop(key, count)
        return [_decode(member) for member in data] if data else []
