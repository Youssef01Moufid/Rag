from pydantic import BaseModel

from .document import Document


class Chunk(BaseModel):
    """A piece of a document, with its exact position in the source."""

    content: str
    source_document: Document
    start_offset: int
    end_offset: int
