from pathlib import Path

import bm25s

from .tokenizer import Tokenizer
from ..models.chunk import Chunk


class LexicalIndex:
    """Build and manage a lexical index using BM25."""

    def __init__(self) -> None:
        self._tokenizer = Tokenizer()
        self._index: bm25s.BM25 | None = None

    def build(self, chunks: list[Chunk]) -> None:
        """Build the BM25 index from a collection of chunks."""

        if not chunks:
            raise ValueError("Cannot index an empty corpus")

        tokenized_corpus = [
            self._tokenizer.tokenize(chunk.content)
            for chunk in chunks
        ]

        corpus = [
            {
                "content": chunk.content,
                "file_path": str(chunk.source_document.file_path),
                "start_offset": chunk.start_offset,
                "end_offset": chunk.end_offset,
            }
            for chunk in chunks
        ]

        index = bm25s.BM25(corpus=corpus)
        index.index(tokenized_corpus)

        self._index = index

    def save(self, path: str | Path) -> None:
        """Persist the index and its chunk metadata."""

        if self._index is None:
            raise ValueError("The index has not been built")

        directory = Path(path)
        directory.mkdir(parents=True, exist_ok=True)

        self._index.save(
            str(directory),
            corpus=self._index.corpus,
        )

    @classmethod
    def load(cls, path: str | Path) -> "LexicalIndex":
        """Restore a previously saved lexical index."""

        instance = cls()

        instance._index = bm25s.BM25.load(
            str(path),
            load_corpus=True,
        )

        return instance