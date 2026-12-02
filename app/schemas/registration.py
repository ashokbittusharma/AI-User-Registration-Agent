from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    session_id: str = Field(
        min_length=10,
        max_length=100
    )

    message: str = Field(
        min_length=1,
        max_length=2000
    )


class ChatResponse(BaseModel):

    session_id: str
    reply: str
    status: str
    registration_data: dict


class AgentChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )

    context: dict = Field(default_factory=dict)