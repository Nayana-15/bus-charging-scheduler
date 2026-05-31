from pathlib import Path

import pandas as pd
import streamlit as st

from scheduler.engine import calculate_schedule
from scheduler.utils import load_scenario

DATA_DIR = Path(__file__).parent / "data"

st.set_page_config(
    page_title="Exponent Bus Charging Scheduler",
    layout="wide",
)

st.title("Exponent Bus Charging Scheduler")
st.caption("Capacity-aware charging plans for intercity electric bus fleets")

scenario_choice = st.selectbox(
    "Select a scheduling scenario",
    sorted(DATA_DIR.glob("scenario*.json")),
    format_func=lambda path: path.stem.replace("scenario", "Scenario "),
)

scenario = load_scenario(scenario_choice)
results = calculate_schedule(scenario)

st.subheader(scenario.name)
st.write(
    "Review the generated charging plan, including charger assignments and "
    "queue delays propagated through the route."
)

battery_col, charging_col, buses_col, stations_col = st.columns(4)
battery_col.metric("Battery range", f"{scenario.battery_range} km")
charging_col.metric("Charging time", f"{scenario.charging_time} min")
buses_col.metric("Total buses", len(scenario.buses))
stations_col.metric("Total stations", len(scenario.route))

with st.expander("Scenario summary", expanded=True):
    weight_col, route_col = st.columns([1, 3])
    weight_col.markdown("**Optimization weights**")
    weight_col.write(f"Individual bus: {scenario.weights.individual}")
    weight_col.write(f"Operator: {scenario.weights.operator}")
    weight_col.write(f"Overall fleet: {scenario.weights.overall}")
    route_col.markdown("**Route stations**")
    route_col.dataframe(
        pd.DataFrame([
            {
                "Station": station.name,
                "Distance from start (km)": station.distance_from_start,
                "Chargers": station.chargers,
            }
            for station in scenario.route
        ]),
        hide_index=True,
        width="stretch",
    )

st.subheader("Bus Charging Schedule")

for result in results:
    with st.container(border=True):
        st.markdown(f"### {result['bus_id']}")
        operator_col, direction_col, arrival_col, wait_col = st.columns(4)
        operator_col.metric("Operator", result["operator"].upper())
        direction_col.metric("Direction", result["direction"].replace("_", " "))
        arrival_col.metric("Arrival time", result["arrival_time"])
        wait_col.metric("Total wait", f"{result['total_wait_time']} min")

        st.markdown("**Charging timeline**")
        if result["charging_plan"]:
            st.dataframe(
                pd.DataFrame([
                    {
                        "Station": charge["station"],
                        "Charger": charge["charger"],
                        "Station arrival": charge["arrival_time"],
                        "Queue wait (min)": charge["wait_time"],
                        "Charge start": charge["charge_start"],
                        "Charge end": charge["charge_end"],
                    }
                    for charge in result["charging_plan"]
                ]),
                hide_index=True,
                width="stretch",
            )
        else:
            st.info("This bus can complete the route without charging.")
