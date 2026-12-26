from pydantic import BaseModel, Field


class MemoriesReceive(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)
    content: str = Field(min_length=1, max_length=2000)
    importance: int = Field(default=5, ge=1, le=10)


class MemoryResponse(BaseModel):
    status: str
    user_id: str
    content: str
    importance: int
    request_id: str
