from decimal import Decimal

import pytest

from app.fees import calculate_fee

@pytest.mark.parametrize(
    "amount, expected",
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_brief_examples(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_just_above_minimum():
    assert calculate_fee(Decimal("70.00")) == Decimal("2.10")


def test_rounds_half_up():
    assert calculate_fee(Decimal("83.50")) == Decimal("2.51")


def test_keeps_cents_instead_of_whole_dollars():
    assert calculate_fee(Decimal("100.17")) == Decimal("3.01")


def test_accepts_float_input_safely():
    assert calculate_fee(66.67) == Decimal("2.00")
    assert calculate_fee(100.0) == Decimal("3.00")


def test_accepts_string_input():
    assert calculate_fee("100.00") == Decimal("3.00")


def test_result_always_has_two_decimal_places():
    assert str(calculate_fee(Decimal("100"))) == "3.00"
    assert str(calculate_fee(Decimal("10"))) == "2.00"


@pytest.mark.parametrize(
    "bad_amount", [0, -5, "abc", None, float("nan"), True]
)
def test_invalid_amounts_are_rejected(bad_amount):
    with pytest.raises(ValueError):
        calculate_fee(bad_amount)