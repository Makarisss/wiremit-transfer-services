from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")   
MIN_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def to_money(value) -> Decimal:
    """Convert a number or string to Decimal safely.

    Floats go through str() first, so 66.67 stays 66.67
    instead of becoming 66.6700000000000017...
    """
    if isinstance(value, bool):
        raise ValueError("Amount must be a number")
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("Amount must be a number")
    if not amount.is_finite():
        raise ValueError("Amount must be a number")
    return amount


def calculate_fee(amount) -> Decimal:
    """Fee is 3% of the amount, rounded half-up to cents, minimum USD 2.00."""
    amount = to_money(amount)
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")

    fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MIN_FEE)

def to_cents(amount: Decimal) -> int:
    """Convert a Decimal dollar amount (max 2 decimals) to whole cents."""
    return int((amount * 100).to_integral_value())