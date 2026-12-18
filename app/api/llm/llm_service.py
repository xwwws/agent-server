from openai import AsyncOpenAI
from openai.types.chat import ChatCompletion
from sqlalchemy.orm import Session

from app.common.prompt import TITLE_PROMPT
from app.core.config import config


class llm_service:
    def __init__(self,openai: AsyncOpenAI):
        self.openai = openai
    async def generate_conv_title(self,message:str):
        result: ChatCompletion = await self.openai.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {"role": 'system','content': f"{TITLE_PROMPT}{message}"}
            ]
        )
        title = result.choices[0].message.content
        return title

        

