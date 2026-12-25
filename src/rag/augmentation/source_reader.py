from pathlib import Path

from ..models.source import MinimalSource
from ..models.source_content import SourceContent


class SourceReader:

    def __init__(self, project_root: str | Path, root_path: str | Path = "data/raw") -> None:

        self._project_root = Path(project_root).resolve()
        self._root_path = (self._project_root / root_path).resolve()

    def _resolve_path(self, source: MinimalSource) -> Path:
        """Resolve a source path and ensure it belongs to the corpus."""

        path = (self._project_root / source.file_path).resolve()

        if not path.is_relative_to(self._root_path):
            raise ValueError(f"Source outside corpus: {path}")

        if not path.is_file():
            raise FileNotFoundError(f"Source file not found: {path}")

        return path

    def _read_file(self, path: Path) -> str:
        return path.read_bytes().decode("utf-8")

    def _validate_range(
        self,
        source: MinimalSource,
        content: str,
    ) -> None:
        """Validate source character offsets against the file content."""

        start = source.first_character_index
        end = source.last_character_index

        if not 0 <= start < end <= len(content):
            raise ValueError(
                f"Invalid character range [{start}:{end}] "
                f"for {source.file_path} "
                f"with length {len(content)}"
            )

    def read(self, source: MinimalSource) -> SourceContent:
        """Extract the original content of a retrieved source."""

        path = self._resolve_path(source)
        content = self._read_file(path)

        self._validate_range(source, content)

        start = source.first_character_index
        end = source.last_character_index

        return SourceContent(
            source=source,
            content=content[start:end],
        )