from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from P402_data_testing_pytest_pandas.src.main import validate

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "filename, expected",
    [
        ("machine_throughput_export.csv", True),
        ("invalid_schema.csv", False),
        ("invalid_date.csv", False),
        ("invalid_duplicate_key.csv", False),
        ("invalid_negative_production.csv", False),
    ],
)
def test_given_validation_fixture_when_checked_then_detect_expected_validity(
    filename, expected
):
    data = pd.read_csv(ROOT / "data" / filename)
    before = data.copy(deep=True)
    assert validate(data)["valid"] == expected
    pd.testing.assert_frame_equal(data, before)


@pytest.mark.parametrize(
    "column, value",
    [
        ("daily_units_produced", np.inf),
        ("daily_units_produced", 1.5),
        ("machine_id", 0),
        ("factory_date", "2026-02-30"),
        ("factory_date", None),
    ],
)
def test_given_out_of_contract_value_when_checked_then_reject(column, value):
    data = pd.DataFrame(
        {
            "factory_id": [1],
            "machine_id": [1],
            "daily_units_produced": [2.0],
            "factory_date": ["2026-01-01"],
        }
    )
    data[column] = value
    assert not validate(data)["valid"]


def test_given_empty_data_when_checked_then_reject():
    assert not validate(
        pd.DataFrame(
            columns=["factory_id", "machine_id", "daily_units_produced", "factory_date"]
        )
    )["valid"]
