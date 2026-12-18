import logging
from pathlib import Path

from tqdm import tqdm

from .document_loader import DocumentLoader
from .chunking.chunker import Chunker
from .chunking.python_chunker import PythonChunker
from .chunking.text_chunker import TextChunker
from ..indexing.bm25_index import LexicalIndex
from ..models.document import Document
from ..models.chunk import Chunk


logger = logging.getLogger(__name__)


class Indexer:
    """Orchestrate the complete indexing pipeline."""

    def __init__(
        self,
        project_root: str | Path,
        root_path: str | Path,
        output_path: str | Path,
        max_chunk_size: int = 2000,
    ) -> None:

        if not 1 <= max_chunk_size <= 2000:
            raise ValueError(
                "max_chunk_size must be between 1 and 2000"
            )

        project_root = Path(project_root).resolve()

        self._output_path = project_root / output_path

        self._loader = DocumentLoader(
            project_root=project_root,
            root_path=root_path,
        )

        self._python_chunker = PythonChunker(
            max_chunk_size=max_chunk_size
        )

        self._text_chunker = TextChunker(
            max_chunk_size=max_chunk_size
        )

        self._lexical_index = LexicalIndex()

    def _select_chunker(
        self, document: Document
    ) -> Chunker | None:
        """Select the appropriate chunker for a document."""

        extension = Path(document.file_path).suffix.lower()

        if extension == ".py":
            return self._python_chunker

        if extension in {".md", ".markdown", ".txt"}:
            return self._text_chunker

        return None

    def _chunk_documents(
        self, documents: list[Document]
    ) -> list[Chunk]:
        """Transform loaded documents into chunks."""

        chunks: list[Chunk] = []

        for document in tqdm(
            documents, desc="Chunking documents"
        ):
            chunker = self._select_chunker(document)

            if chunker is None:
                continue

            chunks.extend(chunker.chunk(document))

        return chunks

    def index(self) -> int:
        """Execute the indexing pipeline and return the chunk count."""

        documents = self._loader.load()

        logger.info("Loaded %d documents", len(documents))

        chunks = self._chunk_documents(documents)

        if not chunks:
            raise ValueError("No chunks generated from the corpus")

        logger.info("Generated %d chunks", len(chunks))

        self._lexical_index.build(chunks)
        self._lexical_index.save(self._output_path)

        logger.info("Index saved to %s", self._output_path)

        return len(chunks)