from tqdm import tqdm

from .retriever import Retriever
from ..models.dataset import RagDataset
from ..models.search_result import (
    MinimalSearchResults,
    StudentSearchResults,
)


class DatasetRetriever:
    """Process retrieval for multiple questions."""

    def __init__(self, retriever: Retriever) -> None:
        self._retriever = retriever

    def retrieve_dataset(
        self,
        dataset: RagDataset,
        k: int = 5,
    ) -> StudentSearchResults:
        """Retrieve relevant sources for every question."""

        if k < 0:
            raise ValueError("k must be non-negative")

        results: list[MinimalSearchResults] = []

        for question in tqdm(
            dataset.rag_questions,
            desc="Retrieving questions",
        ):
            result = self._retriever.retrieve(question, k)
            results.append(result)

        return StudentSearchResults(
            search_results=results,
            k=k,
        )