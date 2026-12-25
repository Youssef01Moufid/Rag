from pathlib import Path

from ..models.source_content import SourceContent


class ContextBuilder:
    """Build structured context from retrieved sources."""

    def _remove_duplicates(
        self,
        sources: list[SourceContent],
    ) -> list[SourceContent]:
        """Remove duplicate sources while preserving retrieval ranking."""

        seen: set[tuple[Path, int, int]] = set()
        unique_sources: list[SourceContent] = []

        for item in sources:
            source = item.source

            key = (
                Path(source.file_path),
                source.first_character_index,
                source.last_character_index,
            )

            if key in seen:
                continue

            seen.add(key)
            unique_sources.append(item)

        return unique_sources

    def _format_source(
        self,
        item: SourceContent,
        index: int,
    ) -> str:
        """Format a retrieved source for the context."""

        source = item.source

        return (
            f"[Source {index}]\n"
            f"File: {source.file_path}\n"
            f"Range: [{source.first_character_index}:"
            f"{source.last_character_index}]\n"
            f"Content:\n"
            f"{item.content}\n"
            f"[/Source {index}]"
        )

    def build(self, sources: list[SourceContent]) -> str:
        """Build a structured context from retrieved sources."""

        unique_sources = self._remove_duplicates(sources)

        formatted_sources: list[str] = []

        for index, item in enumerate(unique_sources, start=1):
            formatted_sources.append(
                self._format_source(item, index)
            )

        return "\n\n".join(formatted_sources)