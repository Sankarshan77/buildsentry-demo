"""Billing module depending on utils."""

from demo_app.utils import normalize_currency


def compute_total(subtotal: float, tax_rate: float) -> float:
    return normalize_currency(subtotal * (1.0 + tax_rate))
