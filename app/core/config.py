from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuration(BaseSettings):
    # 不写默认值：缺配置时进程直接起不来，别等接口调用才炸
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_PASSWORD: str
    REDIS_DB: int

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    JWT_EXPORES_DAYS: int
    JWT_TOKEN_EXPORES_SEC: int

    OPENAI_MODEL: str
    OPENAI_API_KEY: str
    OPENAI_API_BASE_URL: str

    AGENT_MAX_LOOP: int

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra="ignore",
    )



config = Configuration()
