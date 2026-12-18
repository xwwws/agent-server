from openai import AsyncOpenAI, OpenAI

from app.core.config import config


async def create_async_openai()-> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=config.OPENAI_API_KEY,
        base_url=config.OPENAI_API_BASE_URL,
    )

def create_openai_client() -> OpenAI:
    return OpenAI(
        api_key=config.OPENAI_API_KEY,
        base_url=config.OPENAI_API_BASE_URL,
        timeout=90,
    )