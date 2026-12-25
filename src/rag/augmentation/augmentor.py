from .source_reader import SourceReader
from .context_builder import ContextBuilder
from .prompt_builder import PromptBuilder
from ..models.search_result import MinimalSearchResults
from ..models.source_content import SourceContent


class Augmentor:
    """Coordinate the augmentation pipeline."""

    def __init__(
        self,
        source_reader: SourceReader,
        context_builder: ContextBuilder,
        prompt_builder: PromptBuilder,
    ) -> None:

        self._source_reader = source_reader
        self._context_builder = context_builder
        self._prompt_builder = prompt_builder

    def augment(self, result: MinimalSearchResults) -> str:
        """Build an augmented prompt from retrieval results."""

        sources: list[SourceContent] = [
            self._source_reader.read(source)
            for source in result.retrieved_sources
        ]

        context = self._context_builder.build(sources)

        return self._prompt_builder.build(
            question=result.question,
            context=context,
        )