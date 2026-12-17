"""Split Markdown and text documents using Chonkie."""

import logging

from chonkie import RecursiveChunker

from .chunker import Chunker


logger = logging.getLogger(__name__)


class TextChunker(Chunker):
    """Provide recursive chunking for text documents."""

    def __init__(self, max_chunk_size: int = 2000) -> None:
        """Initialize the text chunking strategy."""

        super().__init__(max_chunk_size)

        self._chunker = RecursiveChunker.from_recipe(
            name="markdown",
            lang="en",
            tokenizer="character",
            chunk_size=self._max_chunk_size,
        )

    def _chunk_content(
        self, content: str
    ) -> list[tuple[int, int]]:
        """Generate character ranges using Chonkie."""

        try:
            chunks = self._chunker.chunk(content)
        except Exception as error:
            logger.warning("Text chunking failed: %s", error)
            return []

        ranges: list[tuple[int, int]] = []

        for chunk in chunks:
            start = chunk.start_index
            end = chunk.end_index

            if not 0 <= start < end <= len(content):
                logger.warning("Invalid source range")
                return []

            if content[start:end] != chunk.text:
                logger.warning("Chunk source content mismatch")
                return []

            ranges.append((start, end))

        return ranges