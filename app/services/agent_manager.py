
from app.config import settings

from app.services.ai_service import AIService

from app.agents.registration_agent import RegistrationAgent
from app.agents.support_agent import SupportAgent


class AgentManager:

    def __init__(self):

        self.ai_service = AIService()

        # Available agent registry
        self.agent_registry = {
            "registration": RegistrationAgent,
            "support": SupportAgent
        }

        # Agents allowed through environment configuration
        self.enabled_agents = {
            name.strip()
            for name in settings.ENABLED_AGENTS.split(",")
            if name.strip()
        }

        self.agents = {}

        # Validate configuration
        unknown_agents = (
            self.enabled_agents - self.agent_registry.keys()
        )

        if unknown_agents:
            raise ValueError(
                f"Unknown agents: {unknown_agents}"
            )

        if settings.DEFAULT_AGENT not in self.enabled_agents:
            raise ValueError(
                "DEFAULT_AGENT must be enabled"
            )

    def get_agent(self, name):

        if name not in self.enabled_agents:
            raise ValueError(
                f"Agent '{name}' is disabled"
            )

        # Create agent only when first requested
        if name not in self.agents:

            agent_class = self.agent_registry[name]

            self.agents[name] = agent_class(
                self.ai_service
            )

        return self.agents[name]

    def list_agents(self):

        return sorted(self.enabled_agents)
