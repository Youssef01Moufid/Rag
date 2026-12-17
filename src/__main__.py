import sys
import time
from pathlib import Path
from typing import Callable

from .rag.indexing.chunking.python_chunker import PythonChunker
from .rag.models.chunk import Chunk
from .rag.models.document import Document


def make_doc(content: str, path: str = "test.py") -> Document:
    return Document(file_path=path, content=content)


def check_invariants(doc: Document, chunks: list[Chunk], size: int) -> None:
    """The four rules that must hold for any file."""
    content = doc.content
    previous_end = 0

    for chunk in chunks:
        assert len(chunk.content) <= size, "chunk too big"
        assert (
            content[chunk.start_offset:chunk.end_offset] == chunk.content
        ), "offsets do not match the text"
        assert chunk.start_offset >= previous_end, "chunks overlap"
        assert (
            content[previous_end:chunk.start_offset].strip() == ""
        ), "text lost between two chunks"
        previous_end = chunk.end_offset

    assert content[previous_end:].strip() == "", "text lost at the end"


SMALL = (
    "import os\n"
    "\n"
    "def a():\n"
    "    return 1\n"
    "\n"
    "def b():\n"
    "    return 2\n"
)


def t_small_file_one_chunk() -> None:
    doc = make_doc(SMALL)
    chunks = PythonChunker(2000).chunk(doc)
    assert len(chunks) == 1, f"expected 1 chunk, got {len(chunks)}"
    assert chunks[0].content == SMALL
    check_invariants(doc, chunks, 2000)


def t_functions_split_with_small_limit() -> None:
    doc = make_doc(SMALL)
    chunks = PythonChunker(30).chunk(doc)
    ranges = [(c.start_offset, c.end_offset) for c in chunks]
    assert len(chunks) == 3, f"expected 3 chunks, got {ranges}"
    assert chunks[1].content.startswith("def a")
    assert chunks[2].content.startswith("def b")
    check_invariants(doc, chunks, 30)


def t_decorator_stays_with_function() -> None:
    doc = make_doc("x = 1\n\n@deco\ndef f():\n    pass\n")
    chunks = PythonChunker(30).chunk(doc)
    holder = [c for c in chunks if "def f" in c.content]
    assert len(holder) == 1
    assert "@deco" in holder[0].content, "decorator separated"
    check_invariants(doc, chunks, 30)


def t_comment_before_function_kept() -> None:
    doc = make_doc("# explains f\ndef f():\n    pass\n")
    chunks = PythonChunker(2000).chunk(doc)
    assert "# explains f" in "".join(c.content for c in chunks)


def t_big_class_split_by_methods() -> None:
    methods = "".join(
        f"    def m{i}(self):\n        return '{'x' * 250}'\n\n"
        for i in range(10)
    )
    doc = make_doc("class Big:\n" + methods)
    chunks = PythonChunker(1000).chunk(doc)
    assert len(chunks) > 1
    check_invariants(doc, chunks, 1000)


def t_empty_and_blank_files() -> None:
    assert PythonChunker(2000).chunk(make_doc("")) == []
    assert PythonChunker(2000).chunk(make_doc("\n\n   \n")) == []


def t_syntax_error_fallback() -> None:
    doc = make_doc("def broken(:\n    pass\n" * 100)
    chunks = PythonChunker(200).chunk(doc)
    assert len(chunks) > 1
    check_invariants(doc, chunks, 200)


def t_null_byte() -> None:
    doc = make_doc("x = 1\x00\n" * 50)
    check_invariants(doc, PythonChunker(100).chunk(doc), 100)


def t_one_huge_line() -> None:
    doc = make_doc("x = '" + "a" * 5000 + "'\n")
    chunks = PythonChunker(2000).chunk(doc)
    assert len(chunks) >= 3
    check_invariants(doc, chunks, 2000)


def t_crlf() -> None:
    doc = make_doc(SMALL.replace("\n", "\r\n"))
    chunks = PythonChunker(30).chunk(doc)
    assert chunks[1].content.startswith("def a")
    check_invariants(doc, chunks, 30)


def t_form_feed_and_unicode_separator() -> None:
    source = 'a = 1\n\x0c\ndef f():\n    return "x\u2028y"\n\nb = 2\n'
    doc = make_doc(source)
    chunks = PythonChunker(30).chunk(doc)
    assert any(c.content.startswith("def f") for c in chunks)
    check_invariants(doc, chunks, 30)


def t_semicolons_same_line() -> None:
    doc = make_doc("a = 1; b = 2\nc = 3\n")
    check_invariants(doc, PythonChunker(8).chunk(doc), 8)


def t_invalid_size_rejected() -> None:
    for bad in (0, -5):
        try:
            PythonChunker(bad)
        except ValueError:
            continue
        raise AssertionError(f"size {bad} was accepted")


def scan_corpus(root: Path) -> bool:
    """Run the 4 rules on every .py file of the real corpus."""
    ok = True

    for size in (2000, 500):
        chunker = PythonChunker(size)
        failures: list[str] = []
        files = 0
        total = 0
        started = time.perf_counter()

        for path in sorted(root.rglob("*.py")):
            try:
                with path.open(encoding="utf-8", newline="") as file:
                    content = file.read()
            except (OSError, UnicodeError):
                continue

            doc = make_doc(content, path.as_posix())
            files += 1

            try:
                chunks = chunker.chunk(doc)
                check_invariants(doc, chunks, size)
                total += len(chunks)
            except Exception as error:
                failures.append(f"{path}: {type(error).__name__}: {error}")

        elapsed = time.perf_counter() - started
        print(f"  size={size}: {files} files, {total} chunks, "
              f"{elapsed:.1f}s, {len(failures)} failures")

        for line in failures[:10]:
            print("    FAIL", line)

        ok = ok and not failures

    return ok


def run_tests() -> int:
    tests: list[Callable[[], None]] = [
        t_small_file_one_chunk,
        t_functions_split_with_small_limit,
        t_decorator_stays_with_function,
        t_comment_before_function_kept,
        t_big_class_split_by_methods,
        t_empty_and_blank_files,
        t_syntax_error_fallback,
        t_null_byte,
        t_one_huge_line,
        t_crlf,
        t_form_feed_and_unicode_separator,
        t_semicolons_same_line,
        t_invalid_size_rejected,
    ]
    failed = 0

    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as error:
            failed += 1
            print(f"FAIL  {test.__name__}: "
                  f"{type(error).__name__}: {error}")

    root = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw")

    if root.is_dir():
        print(f"\nScanning {root} ...")
        if not scan_corpus(root):
            failed += 1
    else:
        print(f"\n(corpus folder '{root}' not found, scan skipped)")

    print(f"\n{'ALL OK' if failed == 0 else str(failed) + ' FAILED'}")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run_tests() else 0)