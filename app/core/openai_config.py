from openai import AsyncOpenAI

from app.core.config import config


async def create_openai():
    return AsyncOpenAI(
        api_key=config.OPENAI_API_KEY,
        base_url=config.OPENAI_API_BASE_URL,
    )