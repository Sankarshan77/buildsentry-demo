"""Isolated search module."""


def tokenize_query(query: str) -> list[str]:
    return [tok.lower() for tok in query.split() if tok]
