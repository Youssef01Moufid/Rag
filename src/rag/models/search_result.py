from pydantic import BaseModel

from .source import MinimalSource


class MinimalSearchResults(BaseModel):
    """Represent retrieval results for a single question."""

    question_id: str
    question: str
    retrieved_sources: list[MinimalSource]


class StudentSearchResults(BaseModel):
    """Represent retrieval results for a collection of questions."""

    search_results: list[MinimalSearchResults]
    k: int