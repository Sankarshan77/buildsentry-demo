from demo_app.utils import normalize_currency


def test_normalize_currency() -> None:
    assert normalize_currency(1.234) == 1.23
