
from abc import ABC, abstractmethod


class BaseAgent(ABC):

    @abstractmethod
    def process(
        self,
        message: str,
        context: dict
    ) -> dict:
        pass
