from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=3)
    limit: int = Field(default=5, ge=1, le=20)


class AskRequest(BaseModel):
    query: str = Field(
        min_length=3,
        max_length=1000
    )