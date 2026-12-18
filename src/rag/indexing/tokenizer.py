class Tokenizer:
    """Transform text into searchable lexical tokens."""

    def tokenize(self, content: str) -> list[str]:
        """Normalize and split content into individual tokens."""
        return content.lower().split()