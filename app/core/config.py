from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    DB_HOST: str = ''
    DB_PORT: int = 0
    DB_USER: str = ''
    DB_PASSWORD: str = ''
    DB_NAME: str = ''

    REDIS_HOST: str = ''
    REDIS_PORT: int = 0
    REDIS_PASSWORD: str = ''
    REDIS_DB: int = 0


    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8"
    )



config = Config()
