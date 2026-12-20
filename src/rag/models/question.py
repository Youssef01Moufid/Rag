from uuid import uuid4

from pydantic import BaseModel, Field

from .source import MinimalSource


class UnansweredQuestion(BaseModel):
    """Represent a question without a reference answer."""

    question_id: str = Field(default_factory=lambda: str(uuid4()))
    question: str


class AnsweredQuestion(UnansweredQuestion):
    """Represent a question with its reference answer and sources."""

    sources: list[MinimalSource]
    answer: str