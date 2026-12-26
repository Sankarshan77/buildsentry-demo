from demo_app.utils import normalize_currency

def compute_total(subtotal: float, tax_rate: float) -> float:
    return normalize_currency(subtotal + tax_rate)
