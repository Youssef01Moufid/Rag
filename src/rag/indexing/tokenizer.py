import re


_WORD = re.compile(r"\w+")
_PART = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")


class Tokenizer:
    """Transform text into searchable lexical tokens."""

    def tokenize(self, text: str) -> list[str]:
        """Extract complete words and identifier components."""

        tokens: list[str] = []

        for word in _WORD.findall(text):
            normalized = word.lower()
            tokens.append(normalized)

            if not word.isascii():
                continue

            for part in _PART.findall(word):
                part = part.lower()

                if part != normalized:
                    tokens.append(part)

        return tokens