import pandas as pd
import pytest
from P401_code_testing_pytest.src.main import certified_driver_totals


@pytest.fixture
def drivers():
    return pd.DataFrame(
        {"driverId": [1, 2], "name": ["A", "B"], "certified": ["Y", "N"]}
    )


@pytest.fixture
def logs():
    return pd.DataFrame(
        {
            "driverId": [1, 1, 2],
            "week": [1, 2, 1],
            "hours-logged": [4, 5, 10],
            "miles-logged": [20, 30, 99],
        }
    )


def test_given_certified_and_uncertified_drivers_when_aggregating_then_include_only_certified(
    drivers, logs
):
    totals = certified_driver_totals(drivers, logs)
    assert totals.to_dict("records") == [
        {"driverId": 1, "name": "A", "hours-logged": 9, "miles-logged": 50}
    ]


def test_given_duplicate_driver_when_joining_then_reject_instead_of_multiplying_totals(
    drivers, logs
):
    with pytest.raises(ValueError):
        certified_driver_totals(pd.concat([drivers, drivers.iloc[[0]]]), logs)


def test_given_unknown_driver_when_joining_then_reject(drivers, logs):
    logs.loc[0, "driverId"] = 99
    with pytest.raises(ValueError):
        certified_driver_totals(drivers, logs)


def test_given_negative_mileage_when_aggregating_then_reject(drivers, logs):
    logs.loc[0, "miles-logged"] = -1
    with pytest.raises(ValueError):
        certified_driver_totals(drivers, logs)


def test_given_infinite_hours_when_aggregating_then_reject(drivers, logs):
    logs["hours-logged"] = float("inf")
    with pytest.raises(ValueError):
        certified_driver_totals(drivers, logs)
