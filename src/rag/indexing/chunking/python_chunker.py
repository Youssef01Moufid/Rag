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


    def _process_node(
        self,
        node: ast.stmt,
        document: Document,
        line_offsets: list[int]
    ) -> list[tuple[int, int]]:
        """Recursively split an AST node into valid source ranges."""

        start, end = self._get_node_range(node, line_offsets)

        size = end - start

        # Case 1: The node respects the maximum chunk size.
        if size <= self._max_chunk_size:
            return [(start, end)]

        # Case 2: The node contains useful child statements.
        if isinstance(
            node,
            (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            ranges: list[tuple[int, int]] = []
            cursor = start

            for child in node.body:
                child_start, child_end = self._get_node_range(
                    child, line_offsets
                )

                # Prevent overlapping ranges and recursion
                # without progress.
                if (
                    child_start < cursor
                    or child_end > end
                    or child_end <= child_start
                    or (child_start == start and child_end == end)
                ):
                    return self._split_oversized_section(
                        document, start, end
                    )

                # Preserve the header and gaps between children.
                if cursor < child_start:
                    ranges.extend(
                        self._split_oversized_section(
                            document, cursor, child_start
                        )
                    )

                # Process the child recursively.
                ranges.extend(
                    self._process_node(
                        child, document, line_offsets
                    )
                )

                cursor = child_end

            # Preserve the remaining source region.
            if cursor < end:
                ranges.extend(
                    self._split_oversized_section(
                        document, cursor, end
                    )
                )

            return ranges

        # Case 3: No useful structural splitting.
        return self._split_oversized_section(
            document, start, end
        )

        

    def chunk(self, document: Document) -> list[Chunk]:
        pass