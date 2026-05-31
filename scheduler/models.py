from dataclasses import dataclass


@dataclass(frozen=True)
class Station:
    name: str
    chargers: int
    distance_from_start: int


@dataclass(frozen=True)
class Bus:
    bus_id: str
    operator: str
    direction: str
    departure_time: str


@dataclass(frozen=True)
class Weights:
    individual: float
    operator: float
    overall: float


@dataclass(frozen=True)
class Scenario:
    name: str
    route: list[Station]
    buses: list[Bus]
    battery_range: int
    charging_time: int
    weights: Weights
