uv run python - <<'EOF'
from pathlib import Path

from src.rag.indexing.bm25_index import LexicalIndex
from src.rag.retrieval.retriever import Retriever
from src.rag.retrieval.dataset_retriever import DatasetRetriever
from src.rag.models.dataset import RagDataset

dataset = RagDataset.model_validate_json(
    Path(
        "data/datasets/AnsweredQuestions/dataset_docs_public.json"
    ).read_text(encoding="utf-8")
)

index = LexicalIndex.load("data/processed/bm25_v2")

retriever = Retriever(index)
dataset_retriever = DatasetRetriever(retriever)

results = dataset_retriever.retrieve_dataset(dataset, k=5)

output = Path(
    "data/output/search_results/AnsweredQuestions/test_docs_v2.json"
)

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(results.model_dump_json(indent=2), encoding="utf-8")

print("Results saved to:", output)
EOF