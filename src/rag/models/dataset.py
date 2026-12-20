from pydantic import BaseModel

from .question import AnsweredQuestion, UnansweredQuestion


class RagDataset(BaseModel):
    """Represent a collection of RAG questions."""

    rag_questions: list[AnsweredQuestion | UnansweredQuestion]