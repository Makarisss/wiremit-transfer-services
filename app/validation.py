from decimal import Decimal

from .fees import to_money

MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
MAX_SQLITE_INT = 2**63 - 1


class ValidationError(ValueError):
    """Raised when the request body is invalid. The message goes to the client."""


def _require_id(payload, name):
    if name not in payload:
        raise ValidationError(f"{name} is required")
    value = payload[name]
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value < 1
        or value > MAX_SQLITE_INT
    ):
        raise ValidationError(f"{name} must be a positive whole number")
    return value


def _require_amount(payload):
    if "amount" not in payload:
        raise ValidationError("amount is required")
    try:
        amount = to_money(payload["amount"])
    except ValueError:
        raise ValidationError("Amount must be a number")
    if amount.as_tuple().exponent < -2:
        raise ValidationError("Amount can have at most 2 decimal places")
    if not (MIN_AMOUNT <= amount <= MAX_AMOUNT):
        raise ValidationError("Amount must be between 10 and 1000")
    return amount


def validate_create_transfer(payload):
    """Return (customer_id, recipient_id, amount) or raise ValidationError."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object")
    return (
        _require_id(payload, "customerId"),
        _require_id(payload, "recipientId"),
        _require_amount(payload),
    )