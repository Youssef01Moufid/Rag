from pydantic import BaseModel
from .source import MinimalSource


class SourceContent(BaseModel):
    source: MinimalSource
    content: str
