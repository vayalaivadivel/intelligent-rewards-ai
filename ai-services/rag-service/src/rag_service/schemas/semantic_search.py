from pydantic import BaseModel, ConfigDict, Field


class SemanticSearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)


class SemanticSearchResult(BaseModel):
    chunk_id: str
    document_id: str
    chunk_index: int
    content: str
    cosine_distance: float
    similarity_score: float


class SemanticSearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[SemanticSearchResult]
