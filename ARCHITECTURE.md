# Architecture Design

## System Overview

The project is a small event-driven scheduling application:

- `data/` stores JSON scenarios with route, fleet, capacity, and weight inputs.
- `scheduler/models.py` defines immutable domain models.
- `scheduler/utils.py` loads and validates scenario data.
- `scheduler/engine.py` produces capacity-aware schedules.
- `app.py` renders scenario summaries and per-bus timelines in Streamlit.

## Data Flow

1. The UI selects a scenario JSON file.
2. The loader converts JSON records into typed domain models and validates
   positive ranges, charger capacity, unique bus IDs, and reachable route legs.
3. The scheduling engine creates one availability heap per station and one
   chronological event queue for bus arrivals.
4. Each station arrival either continues immediately or creates a charging
   reservation. Any charger wait is accumulated and propagated downstream.
5. The UI displays route metrics and the resulting bus schedules.

## Scheduling Strategy

The baseline uses an explainable first-come, first-served policy. Every bus
starts fully charged and travels at an assumed average speed of 60 km/h. At each
station, the engine checks whether the remaining range covers the next route
leg. When charging is needed, it selects the station's earliest available
charger from a min-heap.

The result for each bus includes its identity, operator, direction, destination
arrival time, total queue wait, and detailed charging plan.

## Queue Handling

Station capacity is represented by one availability entry per charger. When a
bus arrives:

- An available charger starts immediately.
- A busy charger delays the bus until its release time.
- The delay updates total wait time and shifts all downstream arrivals.
- Chronological event processing provides deterministic FCFS queue ordering.

## Scalability Approach

The event-driven design avoids minute-by-minute simulation. Charger selection
uses heap operations, so it remains efficient as fleet and station counts grow.
For production scale, scenario files can be replaced with a database-backed
repository while retaining the scheduling interface.

## Assumptions

- Distances are cumulative kilometers from the route origin.
- Each route leg is reachable on a fully charged battery.
- Charging restores full configured range and has a fixed duration.
- Buses do not charge after reaching the destination.
- Scenario weights capture future optimization intent but do not alter the FCFS
  baseline.

## Future Improvements

- Use optimization weights in a priority or mathematical-programming scheduler.
- Support partial charging, state-of-charge curves, and charger power levels.
- Add reservations, traffic forecasts, downtime, and live telemetry.
- Persist schedule runs for auditability and operational monitoring.
- Expose an API and add regression tests around queue behavior.
