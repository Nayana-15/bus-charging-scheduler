from dataclasses import dataclass, field
from datetime import datetime, timedelta
import heapq
from itertools import count
from typing import Any

from scheduler.models import Bus, Scenario

AVERAGE_SPEED_KMPH = 60


@dataclass
class _BusState:
    bus: Bus
    remaining_range: int
    total_wait_minutes: int = 0
    charging_plan: list[dict[str, Any]] = field(default_factory=list)


def _travel_time(distance_km: int) -> timedelta:
    return timedelta(minutes=(distance_km / AVERAGE_SPEED_KMPH) * 60)


def _format_time(value: datetime) -> str:
    day_offset = value.day - 1
    suffix = f" (+{day_offset}d)" if day_offset else ""
    return f"{value:%H:%M}{suffix}"


def _needs_charge(scenario: Scenario, station_index: int, remaining_range: int) -> bool:
    if station_index == len(scenario.route) - 1:
        return False
    station = scenario.route[station_index]
    next_station = scenario.route[station_index + 1]
    return remaining_range < next_station.distance_from_start - station.distance_from_start


def calculate_schedule(scenario: Scenario) -> list[dict[str, Any]]:
    """Build an FCFS schedule while respecting each station's charger capacity."""
    station_availability: dict[str, list[tuple[datetime, int]]] = {}
    for station in scenario.route:
        chargers = [
            (datetime.min, charger_id)
            for charger_id in range(1, station.chargers + 1)
        ]
        heapq.heapify(chargers)
        station_availability[station.name] = chargers

    events: list[tuple[datetime, int, int, _BusState]] = []
    event_order = count()
    for bus in scenario.buses:
        departure = datetime.strptime(bus.departure_time, "%H:%M")
        first_station = scenario.route[0]
        arrival = departure + _travel_time(first_station.distance_from_start)
        state = _BusState(
            bus=bus,
            remaining_range=scenario.battery_range - first_station.distance_from_start,
        )
        heapq.heappush(events, (arrival, next(event_order), 0, state))

    results: list[dict[str, Any]] = []
    while events:
        arrival, _, station_index, state = heapq.heappop(events)
        station = scenario.route[station_index]

        if _needs_charge(scenario, station_index, state.remaining_range):
            available_at, charger_id = heapq.heappop(station_availability[station.name])
            charge_start = max(arrival, available_at)
            wait_minutes = int((charge_start - arrival).total_seconds() // 60)
            charge_end = charge_start + timedelta(minutes=scenario.charging_time)
            heapq.heappush(station_availability[station.name], (charge_end, charger_id))
            state.total_wait_minutes += wait_minutes
            state.remaining_range = scenario.battery_range
            state.charging_plan.append({
                "station": station.name,
                "charger": charger_id,
                "arrival_time": _format_time(arrival),
                "wait_time": wait_minutes,
                "charge_start": _format_time(charge_start),
                "charge_end": _format_time(charge_end),
            })
            departure = charge_end
        else:
            departure = arrival

        if station_index == len(scenario.route) - 1:
            results.append({
                "bus_id": state.bus.bus_id,
                "operator": state.bus.operator,
                "direction": state.bus.direction,
                "arrival_time": _format_time(arrival),
                "total_wait_time": state.total_wait_minutes,
                "charging_plan": state.charging_plan,
            })
            continue

        next_station = scenario.route[station_index + 1]
        distance = next_station.distance_from_start - station.distance_from_start
        state.remaining_range -= distance
        next_arrival = departure + _travel_time(distance)
        heapq.heappush(
            events,
            (next_arrival, next(event_order), station_index + 1, state),
        )

    return sorted(results, key=lambda result: result["bus_id"])
