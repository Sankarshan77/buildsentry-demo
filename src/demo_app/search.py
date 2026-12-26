def tokenize_query(query: str) -> list[str]:
    return [t.strip().lower() for t in query.split() if t.strip()]
