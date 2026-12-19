from pydantic import BaseModel, Field


class LLMGenerationRequest(BaseModel):
    system_prompt: str = Field(min_length=1, max_length=10000)
    user_prompt: str = Field(min_length=1, max_length=20000)


class LLMGenerationResponse(BaseModel):
    answer: str
