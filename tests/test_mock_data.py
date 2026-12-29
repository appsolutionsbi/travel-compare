import unittest
from datetime import date, timedelta
from decimal import Decimal

from models import (
    ComparisonResult,
    CostBreakdown,
    TravelOption,
    TripRequest,
)
from mock_data import calculate_totals, compare_trip


class ComparisonTests(unittest.TestCase):

    def setUp(self):
        self.departure = date.today() + timedelta(days=7)

    def make_request(self, **overrides):
        fields = dict(
            origin_zip="60601",
            destination_zip="10001",
            departure_date=self.departure,
            return_date=None,
            travelers=1,
            vehicle_mpg=32,
        )
        fields.update(overrides)
        return TripRequest(**fields)

    def test_three_modes(self):
        result = compare_trip(self.make_request())

        self.assertIsInstance(result, ComparisonResult)
        self.assertEqual(
            [option.transportation_mode for option in result.options],
            ["flight", "driving", "train"],
        )
        self.assertTrue(
            all(isinstance(option, TravelOption) for option in result.options)
        )
        self.assertTrue(
            all(option.data_source.price_type == "mock" for option in result.options)
        )

    def test_round_trip_doubles_cost_and_time(self):
        single = compare_trip(self.make_request()).options
        double = compare_trip(
            self.make_request(
                return_date=self.departure + timedelta(days=2)
            )
        ).options

        for a, b in zip(single, double):
            self.assertAlmostEqual(
                a.total_cost_usd * 2,
                b.total_cost_usd,
                delta=Decimal("0.02"),
            )
            self.assertEqual(
                a.duration_minutes * 2,
                b.duration_minutes,
            )

    def test_travelers_share_driving_cost(self):
        one = compare_trip(
            self.make_request(travelers=1)
        ).options

        four = compare_trip(
            self.make_request(travelers=4)
        ).options

        self.assertEqual(
            one[1].total_cost_usd,
            four[1].total_cost_usd,
        )
        self.assertGreater(
            four[0].total_cost_usd,
            one[0].total_cost_usd,
        )
        self.assertLess(
            four[1].cost_per_traveler_usd,
            one[1].cost_per_traveler_usd,
        )

    def test_fuel_efficiency_affects_driving_cost(self):
        low = compare_trip(
            self.make_request(vehicle_mpg=20)
        ).options[1].total_cost_usd

        high = compare_trip(
            self.make_request(vehicle_mpg=40)
        ).options[1].total_cost_usd

        self.assertGreater(low, high)

    def test_default_cost_breakdown_and_rounding(self):
        driving = compare_trip(self.make_request()).options[1]

        self.assertEqual(
            driving.cost_breakdown.fuel_usd,
            Decimal("81.25"),
        )
        self.assertEqual(
            driving.total_cost_usd,
            Decimal("121.25"),
        )
        self.assertEqual(
            driving.cost_per_traveler_usd,
            Decimal("121.25"),
        )
        self.assertEqual(
            driving.distance_miles,
            Decimal("800"),
        )

    def test_incomplete_costs_are_not_zero(self):
        breakdown = CostBreakdown(
            tickets_usd=Decimal("10")
        )

        self.assertEqual(
            calculate_totals(breakdown, 1),
            (None, None),
        )

    def test_same_origin_destination(self):
        with self.assertRaises(ValueError):
            compare_trip(
                self.make_request(destination_zip="60601")
            )

    def test_invalid_return_date(self):
        with self.assertRaises(ValueError):
            compare_trip(
                self.make_request(
                    return_date=self.departure - timedelta(days=1)
                )
            )

    def test_invalid_mpg(self):
        with self.assertRaises(ValueError):
            compare_trip(
                self.make_request(vehicle_mpg=0)
            )

    def test_unknown_location(self):
        with self.assertRaises(ValueError):
            compare_trip(
                self.make_request(destination_zip="99999")
            )


if __name__ == "__main__":
    unittest.main()