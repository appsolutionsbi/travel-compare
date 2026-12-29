"""Synthetic travel data for frontend development. These are not travel quotes."""

from decimal import Decimal, ROUND_HALF_UP

from models import (
    ComparisonResult,
    CostBreakdown,
    DataSource,
    TravelOption,
    TripRequest,
)

CITIES = {
    "60601": {"name": "Chicago, IL", "coords": (41.8819, -87.6278)},
    "10001": {"name": "New York, NY", "coords": (40.7506, -73.9972)},
    "63101": {"name": "St. Louis, MO", "coords": (38.6312, -90.1917)},
}

# All figures below are deliberately synthetic. Time is door-to-door per leg.
ROUTES = {
    frozenset(("60601", "10001")): {
        "miles": 800, "drive_hours": 14, "flight_hours": 5, "train_hours": 21,
        "flight_fare": 160, "train_fare": 100, "tolls": 40,
        "flight_ground": 70, "train_ground": 30,
    },
    frozenset(("60601", "63101")): {
        "miles": 300, "drive_hours": 5.5, "flight_hours": 4, "train_hours": 6.5,
        "flight_fare": 120, "train_fare": 40, "tolls": 0,
        "flight_ground": 45, "train_ground": 20,
    },
    frozenset(("10001", "63101")): {
        "miles": 950, "drive_hours": 16, "flight_hours": 5.5, "train_hours": 25,
        "flight_fare": 190, "train_fare": 130, "tolls": 35,
        "flight_ground": 60, "train_ground": 25,
    },
}

FUEL_PRICE = Decimal("3.25")
CENT = Decimal("0.01")
ZERO = Decimal("0.00")


def round_currency(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_totals(
    costs: CostBreakdown,
    travelers: int,
) -> tuple[Decimal | None, Decimal | None]:

    amounts = costs.model_dump().values()

    if any(amount is None for amount in amounts):
        return None, None

    total = round_currency(sum(amounts, ZERO))

    return total, round_currency(total / travelers)


def compare_trip(request: TripRequest) -> ComparisonResult:
    route = ROUTES.get(
        frozenset((request.origin_zip, request.destination_zip))
    )

    if route is None:
        raise ValueError("Choose one of the supported demo routes.")

    legs = 2 if request.return_date is not None else 1

    def result(
        mode,
        hours,
        *,
        tickets=ZERO,
        fuel=ZERO,
        tolls=ZERO,
        ground=ZERO,
        distance_miles=None,
    ):
        costs = CostBreakdown(
            tickets_usd=round_currency(Decimal(tickets)),
            fuel_usd=round_currency(Decimal(fuel)),
            tolls_usd=round_currency(Decimal(tolls)),
            parking_usd=ZERO,
            baggage_usd=ZERO,
            ground_transportation_usd=round_currency(
                Decimal(ground)
            ),
        )

        total, per_traveler = calculate_totals(
            costs, request.travelers
        )

        return TravelOption(
            transportation_mode=mode,
            distance_miles=distance_miles,
            duration_minutes=int(hours * 60 * legs),
            total_cost_usd=total,
            cost_per_traveler_usd=per_traveler,
            cost_breakdown=costs,
            data_source=DataSource(
                provider="Synthetic demo data",
                price_type="mock",
            ),
            availability_status="available",
        )

    return ComparisonResult(
        trip=request,
        options=[
            result(
                "flight",
                route["flight_hours"],
                tickets=route["flight_fare"] * request.travelers * legs,
                ground=route["flight_ground"] * legs,
            ),
            result(
                "driving",
                route["drive_hours"],
                fuel=(
                    Decimal(route["miles"] * legs)
                    / request.vehicle_mpg
                    * FUEL_PRICE
                ),
                tolls=route["tolls"] * legs,
                distance_miles=Decimal(route["miles"] * legs),
            ),
            result(
                "train",
                route["train_hours"],
                tickets=route["train_fare"] * request.travelers * legs,
                ground=route["train_ground"] * legs,
            ),
        ],
    )