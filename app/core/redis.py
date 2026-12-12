import json

from app.core.config import config


import redis.asyncio as redis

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


class RedisHelper:
    @staticmethod
    async def set(key: str, value, expire: int | None = None):
        """
        异步地将键值对写入 Redis 缓存。

        对于 dict / list 类型的值,会先自动序列化为 JSON 字符串再存储,
        其余类型则原样交给 Redis 客户端处理。

        Args:
            key (str): Redis 缓存键。
            value: 要缓存的值。支持 dict、list(会自动 JSON 序列化),
                以及 Redis 客户端本身支持的 str / bytes / int / float 等类型。
            expire (int | None): 过期时间,单位为秒。默认为 None,表示永不过期。

        Returns:
            任意: Redis ``SET`` 命令的执行结果,通常为 True / "OK"(取决于客户端实现)。

        Raises:
            TypeError: 当 value 为 set 等 JSON 无法序列化、且 Redis 客户端也不支持的类型时。
            redis.exceptions.DataError: 当 value 类型不被 Redis 客户端接受时。

        Example:
            >>> await Cache.set("user:1", {"name": "张三"}, expire=60)
            >>> await Cache.set("token", "abc123")
        """
        if isinstance(value, (dict, list, tuple, set)):
            if isinstance(value, set):
                value = list(value)
            value = json.dumps(value, ensure_ascii=False)
        return await redis_client.set(key, value, ex=expire)


    @staticmethod
    async def get(key):
        data = await redis_client.get(key)
        return data

    @staticmethod
    async def remove(*keys):
        if not keys:
            return 0
        return await redis_client.delete(*keys) 