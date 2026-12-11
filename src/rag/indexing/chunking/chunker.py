from abc import ABC, abstractmethod
from ...models.chunk import Chunk
from ...models.document import Document


class Chunker(ABC):

    def __init__(self, max_chunk_size: int) -> None:

        self.max_chunk_size = max_chunk_size

    @abstractmethod
    def chunk(self, document: Document) -> list[Chunk]:
        pass
