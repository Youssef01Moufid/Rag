from pathlib import Path
from 

class DocumentLoader:

    def __init__(
            self,
            root_path: Path, 
            allowed_extensions: set[str],
            excluded_directorie: set[str]
        ) -> None:

        self.root_path = root_path
        self.allowed_extensions = allowed_extensions
        self.excluded_directorie = excluded_directorie

    def load(self) -> list[Document]:
        pass

    def _discover_files() -> list[Path]:
        pass

    def _is_valid_file(path: Path) -> bool:
        pass

    def _read_file(path: Path) -> Document:
        pass
