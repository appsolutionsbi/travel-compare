"""Synthetic travel data for frontend development. These are not travel quotes."""

from dataclasses import dataclass
from datetime import date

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

FUEL_PRICE = 3.25


@dataclass(frozen=True)
class TripRequest:
    origin_zip: str
    destination_zip: str
    departure: date
    return_date: date | None
    travelers: int
    mpg: float


def compare_trip(request: TripRequest) -> list[dict]:
    """Return a consistent mock result for each mode, with group costs in USD."""
    if request.origin_zip == request.destination_zip:
        raise ValueError("Origin and destination must be different.")
    route = ROUTES.get(frozenset((request.origin_zip, request.destination_zip)))
    if route is None:
        raise ValueError("Choose one of the supported demo routes.")
    if request.departure < date.today():
        raise ValueError("Departure cannot be in the past.")
    if request.return_date and request.return_date < request.departure:
        raise ValueError("Return date must be on or after departure.")
    if not 1 <= request.travelers <= 10 or not 5 <= request.mpg <= 150:
        raise ValueError("Enter 1–10 travelers and 5–150 MPG.")

    legs = 2 if request.return_date is not None else 1

    def result(mode, hours, *, tickets=0, fuel=0, tolls=0, ground=0):
        group_cost = round(tickets + fuel + tolls + ground, 2)
        return {
            "Mode": mode,
            "Tickets": round(tickets, 2),
            "Fuel": round(fuel, 2),
            "Tolls": round(tolls, 2),
            "Ground transport": round(ground, 2),
            "Total cost": group_cost,
            "Per traveler": round(group_cost / request.travelers, 2),
            "Total hours": round(hours * legs, 2),
        }

    return [
        result("Flight", route["flight_hours"],
               tickets=route["flight_fare"] * request.travelers * legs,
               ground=route["flight_ground"] * legs),
        result("Driving", route["drive_hours"],
               fuel=route["miles"] * legs / request.mpg * FUEL_PRICE,
               tolls=route["tolls"] * legs),
        result("Train", route["train_hours"],
               tickets=route["train_fare"] * request.travelers * legs,
               ground=route["train_ground"] * legs),
    ]
