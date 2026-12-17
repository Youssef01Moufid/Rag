"""Abstract base class for document chunking strategies."""

from abc import ABC, abstractmethod

from ...models.document import Document
from ...models.chunk import Chunk


class Chunker(ABC):
    """Define the common workflow for document chunking."""

    def __init__(self, max_chunk_size: int = 2000) -> None:
        """Initialize and validate the maximum chunk size."""

        if not 1 <= max_chunk_size <= 2000:
            raise ValueError(
                "max_chunk_size must be between 1 and 2000"
            )

        self._max_chunk_size = max_chunk_size

    @abstractmethod
    def _chunk_content(
        self, content: str
    ) -> list[tuple[int, int]]:
        """Split content using a strategy-specific algorithm."""

        raise NotImplementedError

    def _split_oversized_section(
        self,
        content: str,
        start: int,
        end: int
    ) -> list[tuple[int, int]]:
        """Split a region while respecting the size limit."""

        ranges: list[tuple[int, int]] = []

        while start < end:
            chunk_end = min(
                start + self._max_chunk_size, end
            )

            if chunk_end < end:
                newline = content.rfind(
                    "\n", start, chunk_end
                )

                if newline != -1:
                    chunk_end = newline + 1

            ranges.append((start, chunk_end))
            start = chunk_end

        return ranges

    def _normalize_ranges(
        self,
        content: str,
        ranges: list[tuple[int, int]]
    ) -> list[tuple[int, int]]:
        """Normalize ranges and preserve source coverage."""

        normalized: list[tuple[int, int]] = []
        cursor = 0
        content_length = len(content)

        for start, end in sorted(ranges):

            if not 0 <= start < end <= content_length:
                return self._split_oversized_section(
                    content, 0, content_length
                )

            if end <= cursor:
                continue

            if start < cursor:
                start = cursor

            if cursor < start:
                normalized.extend(
                    self._split_oversized_section(
                        content, cursor, start
                    )
                )

            normalized.extend(
                self._split_oversized_section(
                    content, start, end
                )
            )

            cursor = end

        if cursor < content_length:
            normalized.extend(
                self._split_oversized_section(
                    content, cursor, content_length
                )
            )

        return normalized

    def _build_chunks(
        self,
        document: Document,
        ranges: list[tuple[int, int]]
    ) -> list[Chunk]:
        """Convert normalized ranges into Chunk objects."""

        chunks: list[Chunk] = []

        for start, end in ranges:
            content = document.content[start:end]

            if not content.strip():
                continue

            chunk = Chunk(
                content=content,
                source_document=document,
                start_offset=start,
                end_offset=end,
            )

            chunks.append(chunk)

        return chunks

    def chunk(self, document: Document) -> list[Chunk]:
        """Split a document into validated chunks."""

        content = document.content

        if not content.strip():
            return []

        ranges = self._chunk_content(content)

        normalized_ranges = self._normalize_ranges(
            content, ranges
        )

        return self._build_chunks(
            document, normalized_ranges
        )
