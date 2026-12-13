from decimal import Decimal, InvalidOperation


def to_decimal(value):
    if isinstance(value, bool) or value is None:
        raise ValueError("amount")
    if isinstance(value, str):
        value = value.strip().replace("Rs", "").replace("₹", "").strip()
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("amount") from None
    if not amount.is_finite():
        raise ValueError("amount")
    return amount


def to_float(value):
    return float(to_decimal(value))


def round_rupees(value):
    return round(to_float(value), 2)


def as_money(value):
    return f"{to_decimal(value):.2f}"


def to_minor_units(value):
    amount = to_decimal(value)
    if amount <= 0:
        raise ValueError("amount")
    try:
        if amount != amount.quantize(Decimal("0.01")):
            raise ValueError("amount")
    except InvalidOperation:
        raise ValueError("amount") from None
    return int(amount * 100)
