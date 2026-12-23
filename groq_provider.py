
import os
from groq import AsyncGroq


class GroqProvider:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError("GROQ_API_KEY is missing")

        self.client = AsyncGroq(api_key=api_key)

    async def generate(self, system_prompt, messages):
        response = await self.client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": system_prompt},
                *messages
            ],
            temperature=0.8,
            max_completion_tokens=1500
        )

        return response.choices[0].message.content
