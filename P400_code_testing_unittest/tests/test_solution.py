import unittest
from P400_code_testing_unittest.src.main import factory_totals


class FactoryTotalsTest(unittest.TestCase):
    def test_given_machines_when_aggregating_then_sum_per_factory(self):
        records = [
            {"factory_id": "2", "machine_id": "1", "daily_units_produced": "10"},
            {"factory_id": "1", "machine_id": "1", "daily_units_produced": "4"},
            {"factory_id": "2", "machine_id": "2", "daily_units_produced": "7"},
        ]
        self.assertEqual(
            factory_totals(records),
            [
                {"factory_id": 1, "daily_units_produced": 4},
                {"factory_id": 2, "daily_units_produced": 17},
            ],
        )

    def test_given_fractional_units_when_aggregating_then_reject_without_truncation(
        self,
    ):
        with self.assertRaises(ValueError):
            factory_totals(
                [{"factory_id": "1", "machine_id": "1", "daily_units_produced": 1.5}]
            )

    def test_given_no_operations_when_aggregating_then_return_empty(self):
        self.assertEqual(factory_totals([]), [])

    def test_given_duplicate_machine_when_aggregating_then_reject(self):
        record = {"factory_id": "1", "machine_id": "1", "daily_units_produced": "4"}
        with self.assertRaises(ValueError):
            factory_totals([record, record])

    def test_given_negative_units_when_aggregating_then_reject(self):
        with self.assertRaises(ValueError):
            factory_totals(
                [{"factory_id": "1", "machine_id": "1", "daily_units_produced": "-1"}]
            )


if __name__ == "__main__":
    unittest.main()
