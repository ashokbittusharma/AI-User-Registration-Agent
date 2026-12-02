
import requests

from app.config import settings


class OllamaProvider:

    def generate(self, system_prompt, user_prompt):

        response = requests.post(
            f"{settings.OLLAMA_BASE_URL}/api/chat",
            json={
                "model": settings.OLLAMA_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["message"]["content"]


class AIService:

    def __init__(self):

        if settings.AI_PROVIDER == "ollama":
            self.provider = OllamaProvider()

        else:
            raise ValueError(
                f"Unsupported AI provider: {settings.AI_PROVIDER}"
            )

    def generate(self, system_prompt, user_prompt):

        return self.provider.generate(
            system_prompt,
            user_prompt
        )
