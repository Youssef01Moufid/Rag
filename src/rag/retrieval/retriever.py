from ..indexing.bm25_index import LexicalIndex
from ..models.question import UnansweredQuestion
from ..models.source import MinimalSource
from ..models.search_result import MinimalSearchResults


class Retriever:
    """Retrieve relevant sources for a single question."""

    def __init__(self, lexical_index: LexicalIndex) -> None:
        self._lexical_index = lexical_index

    def retrieve(
        self,
        question: UnansweredQuestion,
        k: int = 5,
    ) -> MinimalSearchResults:
        """Retrieve and format the most relevant sources."""

        results = self._lexical_index.search(
            query=question.question,
            k=k,
        )

        sources: list[MinimalSource] = []

        for result in results:
            source = MinimalSource(
                file_path=str(result["file_path"]),
                first_character_index=int(result["start_offset"]),
                last_character_index=int(result["end_offset"]),
            )

            sources.append(source)

        return MinimalSearchResults(
            question_id=question.question_id,
            question=question.question,
            retrieved_sources=sources,
        )