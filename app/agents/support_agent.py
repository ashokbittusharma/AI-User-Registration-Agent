
from app.agents.base_agent import BaseAgent


class SupportAgent(BaseAgent):

    def __init__(self, ai_service):

        self.ai_service = ai_service

        self.system_prompt = """
        You are a helpful customer support assistant.

        Answer user questions clearly and politely.

        Do not invent company policies or facts.
        If you do not know something, say so.
        """

    def process(self, message: str, context: dict) -> dict:

        response = self.ai_service.generate(
            self.system_prompt,
            message
        )

        return {
            "reply": response,
            "intent": "support"
        }
