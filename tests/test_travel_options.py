from datetime import date
from decimal import Decimal
import unittest

from pydantic import ValidationError

from models import (
    ComparisonResult,
    CostBreakdown,
    DataSource,
    TravelOption,
    TripRequest,
)


class TestTravelOption(unittest.TestCase):
    def make_option(self, **overrides):
        fields = dict(
            transportation_mode="flight",
            cost_breakdown=CostBreakdown(
                tickets_usd=Decimal("120.00")
            ),
            data_source=DataSource(
                provider="Demo",
                price_type="mock",
            ),
            availability_status="unknown",
        )
        fields.update(overrides)
        return TravelOption(**fields)

    def test_missing_cost_and_duration_remain_none(self):
        option = self.make_option()

        self.assertIsNone(option.total_cost_usd)
        self.assertIsNone(option.cost_per_traveler_usd)
        self.assertIsNone(option.duration_minutes)

    def test_invalid_mode_and_availability(self):
        for fields in (
            {"transportation_mode": "bus"},
            {"availability_status": "cancelled"},
        ):
            with self.subTest(fields=fields):
                with self.assertRaises(ValidationError):
                    self.make_option(**fields)

    def test_negative_distance_duration_and_cost(self):
        for fields in (
            {"distance_miles": -1},
            {"duration_minutes": -1},
            {"total_cost_usd": Decimal("-0.01")},
            {"cost_per_traveler_usd": Decimal("-0.01")},
        ):
            with self.subTest(fields=fields):
                with self.assertRaises(ValidationError):
                    self.make_option(**fields)


class TestComparisonResult(unittest.TestCase):
    def setUp(self):
        self.trip = TripRequest(
            origin_zip="60601",
            destination_zip="10001",
            departure_date=date.today(),
        )

        self.option = TravelOption(
            transportation_mode="train",
            cost_breakdown=CostBreakdown(),
            data_source=DataSource(
                provider="Demo",
                price_type="mock",
            ),
            availability_status="unknown",
        )

    def test_valid_nested_models(self):
        result = ComparisonResult(
            trip=self.trip,
            options=[self.option],
        )

        self.assertIsInstance(result.trip, TripRequest)
        self.assertIsInstance(result.options[0], TravelOption)
        self.assertEqual(
            result.options[0].transportation_mode,
            "train",
        )

    def test_invalid_nested_option_rejected(self):
        invalid_option = self.option.model_dump()
        invalid_option["transportation_mode"] = "bus"

        with self.assertRaises(ValidationError):
            ComparisonResult(
                trip=self.trip,
                options=[invalid_option],
            )

    def test_invalid_nested_request_rejected(self):
        invalid_trip = self.trip.model_dump()
        invalid_trip["travelers"] = 0

        with self.assertRaises(ValidationError):
            ComparisonResult(
                trip=invalid_trip,
                options=[self.option],
            )


if __name__ == "__main__":
    unittest.main()