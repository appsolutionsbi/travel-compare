from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, model_validator


ZipCode = Annotated[str, Field(pattern=r"^[0-9]{5}$")]
Money = Annotated[Decimal, Field(ge=0, decimal_places=2)]


class TripRequest(BaseModel):
    origin_zip: ZipCode
    destination_zip: ZipCode
    departure_date: date
    return_date: date | None = None
    travelers: int = Field(default=1, gt=0, strict=True)
    vehicle_mpg: Decimal = Field(default=Decimal("32"), gt=0)

    @model_validator(mode="after")
    def validate_trip(self):
        if self.origin_zip == self.destination_zip:
            raise ValueError("Origin and destination must differ")

        if self.departure_date < date.today():
            raise ValueError("Departure cannot be in the past")

        if self.return_date and self.return_date < self.departure_date:
            raise ValueError("Return cannot precede departure")

        return self


class DataSource(BaseModel):
    provider: str
    retrieved_at: datetime | None = None
    price_type: Literal["retrieved", "estimated", "manual", "mock"]


class CostBreakdown(BaseModel):
    tickets_usd: Money | None = None
    fuel_usd: Money | None = None
    tolls_usd: Money | None = None
    parking_usd: Money | None = None
    baggage_usd: Money | None = None
    ground_transportation_usd: Money | None = None


class TravelOption(BaseModel):
    transportation_mode: Literal["flight", "driving", "train"]
    distance_miles: Decimal | None = Field(default=None, ge=0)
    departure_at: datetime | None = None
    arrival_at: datetime | None = None
    duration_minutes: int | None = Field(default=None, ge=0)
    total_cost_usd: Money | None = None
    cost_per_traveler_usd: Money | None = None
    cost_breakdown: CostBreakdown
    data_source: DataSource
    availability_status: Literal[
        "available", "unavailable", "unknown"
    ]


class ComparisonResult(BaseModel):
    trip: TripRequest
    options: list[TravelOption]