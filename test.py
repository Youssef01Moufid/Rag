uv run python - <<'EOF'
from pathlib import Path

from src.rag.indexing.bm25_index import LexicalIndex
from src.rag.retrieval.retriever import Retriever
from src.rag.retrieval.dataset_retriever import DatasetRetriever
from src.rag.models.dataset import RagDataset

dataset_path = Path(
    "data/datasets/UnansweredQuestions/dataset_code_public.json"
)

dataset = RagDataset.model_validate_json(
    dataset_path.read_text(encoding="utf-8")
)

index = LexicalIndex.load("data/processed/bm25_v2")

retriever = Retriever(index)
dataset_retriever = DatasetRetriever(retriever)

results = dataset_retriever.retrieve_dataset(dataset, k=5)

output = Path(
    "data/output/search_results/UnansweredQuestions/test_code_v2.json"
)

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(results.model_dump_json(indent=2), encoding="utf-8")

print("Questions:", len(dataset.rag_questions))
print("Results saved to:", output)
EOF