import unittest

from datetime import date, timedelta
from decimal import Decimal

from pydantic import ValidationError

from models import TripRequest, CostBreakdown, DataSource


class TestTripRequest(unittest.TestCase):

    def setUp(self):
        self.trip = {
            "origin_zip": "60601",
            "destination_zip": "10001",
            "departure_date": date.today(),
        }

    def test_default_values(self):
        trip = TripRequest(**self.trip)

        self.assertEqual(trip.travelers, 1)
        self.assertEqual(trip.vehicle_mpg, Decimal("32"))
        self.assertIsInstance(trip.vehicle_mpg, Decimal)
        self.assertIsNone(trip.return_date)

    def test_same_origin_and_destination(self):
        self.trip["destination_zip"] = "60601"

        with self.assertRaises(ValidationError):
            TripRequest(**self.trip)

    def test_invalid_zip(self):
        self.trip["origin_zip"] = "ABC"

        with self.assertRaises(ValidationError):
            TripRequest(**self.trip)

    def test_departure_in_past(self):
        self.trip["departure_date"] = date.today() - timedelta(days=1)

        with self.assertRaises(ValidationError):
            TripRequest(**self.trip)

    def test_invalid_return_date(self):
        self.trip["return_date"] = date.today() - timedelta(days=1)

        with self.assertRaises(ValidationError):
            TripRequest(**self.trip)

    def test_invalid_travelers(self):
        for value in [0, -1, 1.5, True]:
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    TripRequest(**self.trip, travelers=value)

    def test_invalid_mpg(self):
        for value in [0, -1]:
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    TripRequest(**self.trip, vehicle_mpg=value)


class TestCostBreakdown(unittest.TestCase):

    def test_missing_cost_remains_none(self):
        costs = CostBreakdown()

        self.assertIsNone(costs.fuel_usd)

    def test_negative_cost(self):
        with self.assertRaises(ValidationError):
            CostBreakdown(fuel_usd=Decimal("-10"))

    def test_monetary_precision(self):
        with self.assertRaises(ValidationError):
            CostBreakdown(fuel_usd=Decimal("10.123"))


class TestDataSource(unittest.TestCase):

    def test_invalid_price_type(self):
        with self.assertRaises(ValidationError):
            DataSource(provider="Test", price_type="invalid")


if __name__ == "__main__":
    unittest.main()