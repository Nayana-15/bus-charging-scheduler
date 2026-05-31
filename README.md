# Exponent Bus Charging Scheduler

## Project Overview

A capacity-aware scheduling prototype for intercity electric bus operations. The
application loads realistic route scenarios, assigns required charging stops,
respects station charger capacity, and shows queue delays as they propagate into
each bus arrival time.

## Setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the Streamlit application:

```powershell
streamlit run app.py
```

## How It Works

Each JSON scenario defines a route, battery range, charging duration, station
capacity, optimization weights, and fleet departure times. The scheduler
processes station arrivals chronologically. A bus charges only when its remaining
range cannot cover the next leg. If all chargers at that stop are occupied, the
bus waits for the first available charger.

The UI provides:

- Scenario selection and route summary
- Battery, charging, fleet, and station metrics
- Per-bus arrival time and accumulated queue delay
- Charging timelines with charger assignments and wait durations

See [ARCHITECTURE.md](ARCHITECTURE.md) for the system design.

## Design Assumptions

- Every bus starts with a full battery.
- Route distances are cumulative kilometers from the origin.
- Buses travel at an average speed of 60 km/h.
- Charging restores the battery to its configured range.
- Charger queues use deterministic first-come, first-served ordering.
- The final route station is the destination, so buses do not charge there.
- Optimization weights are scenario metadata for a future objective-based
  scheduler; the current baseline intentionally uses explainable FCFS behavior.

## Tradeoffs

The event-driven baseline is deterministic, readable, and suitable for
demonstrating queue propagation. It does not model traffic variation, partial
charging, battery degradation, reservations, or priority dispatch. Those
features would require additional operational data and an optimization layer.

## Future Enhancements

- Optimize charger allocation with weighted wait-time objectives
- Add partial charging and state-of-charge curves
- Model traffic, breakdowns, and charger downtime
- Persist schedules and compare scenario outcomes
- Add automated tests and API endpoints for fleet-system integration
