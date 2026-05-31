import json
from datetime import datetime
from pathlib import Path
from typing import Union

from scheduler.models import Bus, Scenario, Station, Weights


def _validate_scenario(scenario: Scenario) -> None:
    if scenario.battery_range <= 0 or scenario.charging_time <= 0:
        raise ValueError("Battery range and charging time must be positive")
    if not scenario.route or not scenario.buses:
        raise ValueError("A scenario must contain route stations and buses")

    previous_distance = 0
    for station in scenario.route:
        if station.chargers <= 0:
            raise ValueError(f"Station {station.name} must have at least one charger")
        if station.distance_from_start <= previous_distance:
            raise ValueError("Station distances must be strictly increasing")
        if station.distance_from_start - previous_distance > scenario.battery_range:
            raise ValueError(f"Station {station.name} is outside the battery range")
        previous_distance = station.distance_from_start

    bus_ids = [bus.bus_id for bus in scenario.buses]
    if len(bus_ids) != len(set(bus_ids)):
        raise ValueError("Bus IDs must be unique")
    for bus in scenario.buses:
        datetime.strptime(bus.departure_time, "%H:%M")


def load_scenario(file_path: Union[str, Path]) -> Scenario:
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    scenario = Scenario(
        name=data["name"],
        route=[Station(**station) for station in data["route"]],
        buses=[Bus(**bus) for bus in data["buses"]],
        battery_range=data["battery_range"],
        charging_time=data["charging_time"],
        weights=Weights(**data["weights"]),
    )
    _validate_scenario(scenario)
    return scenario
