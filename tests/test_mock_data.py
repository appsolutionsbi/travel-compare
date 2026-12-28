"""Calculation and input-validation tests for the synthetic provider."""
import unittest
from datetime import date, timedelta

from mock_data import TripRequest, compare_trip


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        self.departure = date.today() + timedelta(days=7)

    def make_request(self, **overrides):
        fields = dict(origin_zip="60601", destination_zip="10001",
                      departure=self.departure, return_date=None, travelers=2, mpg=28)
        fields.update(overrides)
        return TripRequest(**fields)

    def test_three_modes(self):
        self.assertEqual([r["Mode"] for r in compare_trip(self.make_request())],
                         ["Flight", "Driving", "Train"])

    def test_round_trip_doubles_cost_and_time(self):
        single = compare_trip(self.make_request())
        double = compare_trip(self.make_request(return_date=self.departure + timedelta(days=2)))
        for a, b in zip(single, double):
            self.assertAlmostEqual(a["Total cost"] * 2, b["Total cost"], delta=0.02)
            self.assertAlmostEqual(a["Total hours"] * 2, b["Total hours"], places=2)

    def test_travelers_share_driving_cost(self):
        one = compare_trip(self.make_request(travelers=1))
        four = compare_trip(self.make_request(travelers=4))
        self.assertEqual(one[1]["Total cost"], four[1]["Total cost"])
        self.assertGreater(four[0]["Total cost"], one[0]["Total cost"])
        self.assertLess(four[1]["Per traveler"], one[1]["Per traveler"])

    def test_fuel_efficiency_affects_driving_cost(self):
        low = compare_trip(self.make_request(mpg=20))[1]["Total cost"]
        high = compare_trip(self.make_request(mpg=40))[1]["Total cost"]
        self.assertGreater(low, high)

    def test_same_origin_destination(self):
        with self.assertRaises(ValueError):
            compare_trip(self.make_request(destination_zip="60601"))

    def test_invalid_return_date(self):
        with self.assertRaises(ValueError):
            compare_trip(self.make_request(return_date=self.departure - timedelta(days=1)))

    def test_invalid_mpg(self):
        with self.assertRaises(ValueError):
            compare_trip(self.make_request(mpg=0))

    def test_unknown_location(self):
        with self.assertRaises(ValueError):
            compare_trip(self.make_request(destination_zip="99999"))


if __name__ == "__main__":
    unittest.main()
