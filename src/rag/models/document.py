from pydantic import BaseModel


class Document(BaseModel):
    """Represent an original document from the corpus."""
    file_path: str
    content: str
