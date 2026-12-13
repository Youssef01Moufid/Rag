from abc import ABC, abstractmethod
from ...models.chunk import Chunk
from ...models.document import Document


class Chunker(ABC):

    def __init__(self, max_chunk_size: int, overlap: int) -> None:

        self.max_chunk_size = max_chunk_size
        self.overlap = overlap
        

    @abstractmethod
    def chunk(self, document: Document) -> list[Chunk]:
        pass

    def _split_oversized_section(
        self,
        document: Document,
        start: int,
        end: int
    ) -> list[tuple[int, int]]:
        """Split a source region while respecting the size limit."""

        ranges: list[tuple[int, int]] = []

        while start < end:
            chunk_end = min(
                start + self._max_chunk_size, end
            )

            if chunk_end < end:
                newline = document.content.rfind(
                    "\n", start, chunk_end
                )

                if newline != -1:
                    chunk_end = newline + 1

            ranges.append((start, chunk_end))

            start = chunk_end

        return ranges

