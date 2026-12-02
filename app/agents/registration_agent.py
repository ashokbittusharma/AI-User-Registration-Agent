
import json

from app.agents.base_agent import BaseAgent


class RegistrationAgent(BaseAgent):

    def __init__(self, ai_service):

        self.ai_service = ai_service

        self.system_prompt = """
        You are an AI user registration assistant.

        Collect:
        - Full name
        - Email address
        - Phone number

        Extract information from natural language.
        Preserve existing information unless corrected.
        Never invent missing information.
        Ask one question at a time.
        Detect confirmation and cancellation.

        Return valid JSON with these fields:
        full_name, email, phone, intent, reply.

        intent must be confirm, cancel, or other.
        Use null for missing information.
        """

    def process(self, message: str, context: dict) -> dict:

        prompt = f"""
        Existing details:
        {json.dumps(context)}

        User message:
        {message}

        Return JSON only.
        """

        response = self.ai_service.generate(
            self.system_prompt,
            prompt
        )

        try:
            result = json.loads(response)

            return result

        except json.JSONDecodeError:

            return {
                "full_name": None,
                "email": None,
                "phone": None,
                "intent": "other",
                "reply": response
            }

