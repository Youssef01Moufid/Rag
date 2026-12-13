import ast
import re

from .chunker import Chunker
from ...models.document import Document
from ...models.chunk import Chunk
import logging

logger = logging.getLogger(__name__)


_LINE_BREAK = re.compile(r"\r\n|\r|\n")

class PythonChunker(Chunker):
    """Split Python documents using their syntax structure."""

    def _build_ast(self, document: Document) -> ast.Module:
        """Build an AST from the original Python source."""
        try:
            return ast.parse(document.content)

        except (SyntaxError, ValueError, RecursionError, MemoryError):
            logger.error("Cannot pars %s, using line splitting", document.file_path)
            return None

    # def _build_line_offsets(self, document: Document) -> list[int]:
    #     """Calculate line start offsets and the end-of-document offset."""

    #     line_offsets: list[int] = []
    #     current_offset: int = 0

    #     lines = document.content.splitlines(keepends=True)

    #     for line in lines:
    #         line_offsets.append(current_offset)
    #         current_offset += len(line)

    #     line_offsets.append(current_offset)

    #     return line_offsets

    def _build_line_offsets(self, document: Document) -> list[int]:

        content = document.content
        offsets: list[int] = [0]

        for match in _LINE_BREAK.finditer(content):
            offsets.append(match.end())

        if offsets[-1] != len(content):
            offsets.append(len(content))

        return offsets

    def _get_node_range(self, node: ast.stmt, line_offsets: list[int]) -> tuple[int, int]:
        """Convert AST line positions into character offsets."""

        start_line = node.lineno
        start: int = line_offsets[start_line - 1]
        end: int = line_offsets[node.end_lineno]

        if isinstance(node,
                      (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
                    ):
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

        if size <= self._max_chunk_size:
            return [(start, end)]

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

                if (
                    child_start < cursor
                    or child_end > end
                    or child_end <= child_start
                    or (child_start == start and child_end == end)
                ):
                    return self._split_oversized_section(
                        document, start, end
                    )

                if cursor < child_start:
                    ranges.extend(
                        self._split_oversized_section(
                            document, cursor, child_start
                        )
                    )

                ranges.extend(
                    self._process_node(
                        child, document, line_offsets
                    )
                )

                cursor = child_end

            if cursor < end:
                ranges.extend(
                    self._split_oversized_section(
                        document, cursor, end
                    )
                )

            return ranges

        return self._split_oversized_section(
            document, start, end
        )

        

    def chunk(self, document: Document) -> list[Chunk]:
        """Split a Python document into AST-based chunks."""

        content = document.content

        if not content.strip():
            return []

        tree = self._build_ast(document)  # returns None on failure

        if tree is None:
            ranges = self._split_oversized_section(document, 0, len(content))
        else:
            line_offsets = self._build_line_offsets(document)
            ranges = self._split_body(
                tree.body, document, line_offsets, 0, len(content)
            )

        return self._build_chunks(document, self._merge_ranges(ranges))

    def _split_body(
        self,
        children: list[ast.stmt],
        document: Document,
        line_offsets: list[int],
        start: int,
        end: int,
    ) -> list[tuple[int, int]]:
        """Cover [start, end) with no holes: nodes plus the gaps between."""

        ranges: list[tuple[int, int]] = []
        cursor = start

        for child in children:
            child_start, child_end = self._get_node_range(child, line_offsets)

            if child_start < cursor:  # same line as previous: `a = 1; b = 2`
                continue

            if cursor < child_start:  # comments / blank lines before the node
                ranges.extend(
                    self._split_oversized_section(document, cursor, child_start)
                )

            ranges.extend(self._process_node(child, document, line_offsets))
            cursor = child_end

        if cursor < end:  # trailing text after the last node
            ranges.extend(self._split_oversized_section(document, cursor, end))

        return ranges

    def _merge_ranges(
        self, ranges: list[tuple[int, int]]
    ) -> list[tuple[int, int]]:
        """Merge contiguous ranges while the result fits the size limit."""

        merged: list[tuple[int, int]] = []

        for start, end in ranges:
            if merged and end - merged[-1][0] <= self._max_chunk_size:
                merged[-1] = (merged[-1][0], end)
            else:
                merged.append((start, end))

        return merged

    def _build_chunks(
        self, document: Document, ranges: list[tuple[int, int]]
    ) -> list[Chunk]:
        """Turn ranges into Chunk objects, skipping blank ones."""

        chunks: list[Chunk] = []

        for start, end in ranges:
            text = document.content[start:end]

            if not text.strip():
                continue

            chunks.append(
                Chunk(
                    content=text,
                    source_document=document,
                    start_offset=start,
                    end_offset=end,
                )
            )

        return chunks

