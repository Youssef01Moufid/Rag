import ast

from .chunker import Chunker
from ...models.document import Document
from ...models.chunk import Chunk


class PythonChunker(Chunker):
    """Split Python documents using their syntax structure."""

    def _build_ast(self, document: Document) -> ast.Module:
        """Build an AST from the original Python source."""
        return ast.parse(document.content)

    def _build_line_offsets(self, document: Document) -> list[int]:
        """Calculate line start offsets and the end-of-document offset."""

        line_offsets: list[int] = []
        current_offset: int = 0

        lines = document.content.splitlines(keepends=True)

        for line in lines:
            line_offsets.append(current_offset)
            current_offset += len(line)

        line_offsets.append(current_offset)

        return line_offsets

    def _get_node_range(self, node: ast.stmt, line_offsets: list[int]) -> tuple[int, int]:
        """Convert AST line positions into character offsets."""

        start_line = node.lineno

        if isinstance(node, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef):
            if node.decorator_list:
                start_line = node.decorator_list[0].lineno

            if node.end_lineno is None:
                raise ValueError("AST node has no ending line")

            start = line_offsets[start_line - 1]
            end = line_offsets[node.end_lineno]

        return start, end


    def _process_node(self) -> None:
        pass

    def chunk(self, document: Document) -> list[Chunk]:
        pass