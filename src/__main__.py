import logging
from pathlib import Path
from .rag.indexing.indexer import Indexer

def main() -> None:
    """Test the complete indexing pipeline."""

    logging.basicConfig(level=logging.INFO)

    indexer = Indexer(
        project_root=Path.cwd(),
        root_path="data/raw",
        output_path="data/processed/bm25",
        max_chunk_size=2000,
    )

    try:
        total_chunks = indexer.index()
        print(f"\nTotal indexed chunks: {total_chunks}")

    except (ValueError, OSError) as error:
        logging.error("Indexing failed: %s", error)


if __name__ == "__main__":
    main()