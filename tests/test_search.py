from demo_app.search import tokenize_query


def test_tokenize_query() -> None:
    assert tokenize_query("Hello World") == ["hello", "world"]
