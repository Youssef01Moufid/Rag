from pathlib import Path
from pydoc import resolve
from ..models.document import Document
import logging
from tqdm import tqdm

logger = logging.getLogger(__name__)


class DocumentLoader:
    """Discover and load documents from a repository."""

    def __init__(
            self,
            root_path: str | Path,
            project_root: str | Path, 
    ) -> None:

        self._project_root = (
            Path(project_root).resolve()
            if project_root
            else Path.cwd()
        )

        self._root_path = (self.project_root / root_path).resolve()
        self._allowed_extensions = {
            '.txt',
            '.md',
            '.py',
        }

        self._excuded_directories = {
            '.git',
            '__pycache__',
            '.pytest_cache',
            '.venv',
            '.mypy_cache',
        }

    def load(self) -> list[Document]:
        """Load all valid documents from the repostory."""

        documents: list[Document] = []

        if not self._root_path.is_dir():
            logger.error(
                "Invalid repository path: %s",
                self._root_path
            )
            return documents

        files = self._discover_files()

        for path in tqdm(files, desc="Loading document"):
            document = self._read_file(path)

            if document is not None:
                documents.append(document)

        return documents

    def _discover_files(self) -> list[Path]:
        """Discover all supported files recursively."""

        paths: list[Path] = []

        for path in self._root_path.rglob("*"):
            if self._is_valid_file(path):
                paths.append(path)

        return sorted(paths)

    def _is_valid_file(self, path: Path) -> bool:
        """check if the file is valid based on its extension and excluded directories."""

        if not path.is_file():
            return False

        if path.suffix.lower() not in self._allowed_extensions:
            return False

        relative_path = path.relative_to(self.root_path)

        for directory in relative_path.parts[:-1]:
            if directory in self._excuded_directories:
                return False

        return True

    def _read_file(self, path: Path) -> Document:
        """Read a file and create its Document object."""

        try:
            with path.open(
                mode="r",
                encoding="utf-8",
                newline=""
            )as file:
                content = file.read()

            relative_path = path.relative_to(self._project_root)

            return Document(
                file_path=relative_path.as_posix(),
                content=content
            )

        except (OSError, UnicodeError, ValueError) as error:
            logger.warning(
                "Cannot read document %s: %s",
                path,
                error
            )
            return None