import unittest
from pathlib import Path

from scheduler.engine import calculate_schedule
from scheduler.utils import load_scenario

DATA_DIR = Path(__file__).parents[1] / "data"


class SchedulerScenarioTests(unittest.TestCase):
    def test_all_scenarios_return_complete_bus_results(self) -> None:
        for path in sorted(DATA_DIR.glob("scenario*.json")):
            with self.subTest(scenario=path.name):
                scenario = load_scenario(path)
                results = calculate_schedule(scenario)

                self.assertEqual(len(results), len(scenario.buses))
                for result in results:
                    self.assertEqual(
                        set(result),
                        {
                            "bus_id",
                            "operator",
                            "direction",
                            "arrival_time",
                            "total_wait_time",
                            "charging_plan",
                        },
                    )

    def test_scenarios_demonstrate_increasing_queue_pressure(self) -> None:
        totals = []
        for path in sorted(DATA_DIR.glob("scenario*.json")):
            results = calculate_schedule(load_scenario(path))
            totals.append(sum(result["total_wait_time"] for result in results))

        self.assertEqual(totals[:2], [0, 0])
        self.assertGreater(totals[2], 0)
        self.assertGreater(totals[3], totals[2])
        self.assertGreater(totals[4], totals[3])

    def test_wait_time_is_propagated_to_later_arrivals(self) -> None:
        scenario = load_scenario(DATA_DIR / "scenario4.json")
        results = calculate_schedule(scenario)

        first_bus = results[0]
        last_bus = results[-1]
        self.assertEqual(first_bus["total_wait_time"], 0)
        self.assertGreater(last_bus["total_wait_time"], 0)
        self.assertNotEqual(first_bus["arrival_time"], last_bus["arrival_time"])


if __name__ == "__main__":
    unittest.main()
