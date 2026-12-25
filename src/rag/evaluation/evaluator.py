from ..models.source import MinimalSource
from ..models.dataset import RagDataset
from ..models.question import AnsweredQuestion
from ..models.search_result import StudentSearchResults

class Evaluator:
    """Evaluate retrieval quality against reference sources."""

    def __init__(self) -> None:
        self._iou_threshold: float = 0.05

    def _calculate_iou(
        self,
        first_character_index_exp: int,
        last_character_index_exp: int,
        first_character_index_ret: int,
        last_character_index_ret: int,
    ) -> float:
        """Calculate the intersection over union of two ranges."""

        length_exp = (
            last_character_index_exp - first_character_index_exp
        )

        length_ret = (
            last_character_index_ret - first_character_index_ret
        )

        if length_exp <= 0 or length_ret <= 0:
            return 0.0

        inters_start = max(
            first_character_index_exp,
            first_character_index_ret,
        )

        inters_end = min(
            last_character_index_exp,
            last_character_index_ret,
        )

        intersection = max(0, inters_end - inters_start)

        union = length_exp + length_ret - intersection

        return intersection / union

    def _is_match(
        self,
        expected: MinimalSource,
        retrieved: MinimalSource,
    ) -> bool:
        """Check whether a retrieved source matches a reference."""

        if expected.file_path != retrieved.file_path:
            return False

        iou = self._calculate_iou(
            expected.first_character_index,
            expected.last_character_index,
            retrieved.first_character_index,
            retrieved.last_character_index,
        )

        return iou >= self._iou_threshold

    def _recall_at_k(
        self,
        expected: list[MinimalSource],
        retrieved: list[MinimalSource],
        k: int,
    ) -> float:
        """Share of expected sources found in the top k results."""

        if not expected or k <= 0:
            return 0.0

        top_k = retrieved[:k]

        found = sum(
            any(self._is_match(source, result) for result in top_k)
            for source in expected
        )

        return found / len(expected)

    def evaluate(
        self,
        dataset: RagDataset,
        results: StudentSearchResults,
        k: int = 5,
    ) -> float:
        """Calculate the mean Recall@k across all evaluable questions."""

        retrieved_by_id = {
            result.question_id: result.retrieved_sources
            for result in results.search_results
        }

        recalls: list[float] = []

        for question in dataset.rag_questions:

            if not isinstance(question, AnsweredQuestion):
                continue

            if not question.sources:
                continue

            retrieved = retrieved_by_id.get(
                question.question_id, []
            )

            recall = self._recall_at_k(
                expected=question.sources,
                retrieved=retrieved,
                k=k,
            )

            recalls.append(recall)

        if not recalls:
            raise ValueError("No evaluable questions found")

        return sum(recalls) / len(recalls)