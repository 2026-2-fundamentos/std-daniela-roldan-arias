"""Casos de formatos ambiguos y unidades que no cubren los tests de entrega."""

import pytest
from P106_limpieza_pandas.src import sales


@pytest.mark.parametrize(
    "value, expected",
    [
        ("$1,250,000", 1250000),
        ("1.250.000", 1250000),
        ("1250.00K", 1250000),
        ("1.250.000.00", 1250000),
        ("$-1,750,000.00", -1750000),
        ("N/A", None),
        ("", None),
    ],
)
def test_given_currency_formats_when_parsed_then_preserve_amount(value, expected):
    assert sales.money(value) == expected


@pytest.mark.parametrize(
    "value, expected", [("2500 g", 2.5), ("2,5 kg", 2.5), ("0.0025 ton", 2.5)]
)
def test_given_different_units_when_parsed_then_return_kilograms(value, expected):
    assert sales.weight(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("01/03/2026", "2026-03-01"),
        ("01/27/2026", "2026-01-27"),
        ("14-07-26", "2026-07-14"),
    ],
)
def test_given_mixed_dates_when_parsed_then_follow_documented_day_first_rule(
    value, expected
):
    assert sales.purchase_date(value) == expected


def test_given_invalid_country_when_normalized_then_reject_instead_of_relabeling():
    with pytest.raises(ValueError):
        sales.country("Perú")
