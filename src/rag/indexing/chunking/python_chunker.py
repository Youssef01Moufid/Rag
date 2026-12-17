"""Split Python source code using Chonkie."""

import logging
from chonkie import CodeChunker
from .chunker import Chunker


logger = logging.getLogger(__name__)


class PythonChunker(Chunker):
    """Provide syntax-aware chunking for Python documents."""

    def __init__(self, max_chunk_size: int = 2000) -> None:
        """Initialize the Python chunking strategy."""

        super().__init__(max_chunk_size)

        self._chunker = CodeChunker(
            language="python",
            tokenizer="character",
            chunk_size=self._max_chunk_size,
        )

    def _build_byte_offsets(
        self, content: str
    ) -> dict[int, int]:
        """Map UTF-8 byte boundaries to character offsets."""

        offsets: dict[int, int] = {0: 0}
        byte_offset = 0

        for index, char in enumerate(content):
            byte_offset += len(char.encode("utf-8"))
            offsets[byte_offset] = index + 1

        return offsets

    def _chunk_content(
        self, content: str
    ) -> list[tuple[int, int]]:
        """Generate character ranges using Chonkie."""

        try:
            chunks = self._chunker.chunk(content)
        except Exception as error:
            logger.warning("Code chunking failed: %s", error)
            return []

        ranges: list[tuple[int, int]] = []

        byte_offsets = (
            None if content.isascii()
            else self._build_byte_offsets(content)
        )

        for chunk in chunks:
            start = chunk.start_index
            end = chunk.end_index

            if byte_offsets is not None:
                if (
                    start not in byte_offsets
                    or end not in byte_offsets
                ):
                    logger.warning("Invalid UTF-8 offsets")
                    return []

                start = byte_offsets[start]
                end = byte_offsets[end]

            if not 0 <= start < end <= len(content):
                logger.warning("Invalid source range")
                return []

            if content[start:end] != chunk.text:
                logger.warning("Chunk source content mismatch")
                return []

            ranges.append((start, end))

        return ranges