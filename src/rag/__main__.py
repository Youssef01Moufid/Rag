import logging

from src.rag.indexing.document_loader import DocumentLoader


def main() -> None:
    """Test the document ingestion process."""

    logging.basicConfig(level=logging.INFO)

    loader = DocumentLoader(
        root_path="/home/ymoufid/Desktop/rag/vllm-0.10.1"
    )

    documents = loader.load()

    print(f"\nTotal documents: {len(documents)}")

    for document in documents[:5]:
        print("-" * 50)
        print(f"Path: {document.file_path}")
        print(f"Size: {len(document.content)} characters")
        print(f"Preview: {document.content[:100]}")


if __name__ == "__main__":
    main()
