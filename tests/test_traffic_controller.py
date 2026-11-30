import unittest

from traffic_controller import Controller, Settings, demand, density, DIRECTIONS


class ControllerTests(unittest.TestCase):
    def test_weighted_demand_and_density(self):
        self.assertEqual(demand({"motorcycle": 4, "bus": 1, "car": 2}), 7)
        self.assertEqual(density(10), "Moderate")
        self.assertEqual(density(25), "Heavy")

    def test_transitions_and_no_conflicting_green(self):
        controller = Controller({"North": 20, "South": 5}, Settings(10, 60, 3, 2, 120))
        controller.start()
        self.assertEqual(controller.active, "North")
        self.assertEqual(controller.green_duration, 30)
        for seconds, phase in ((30, "yellow"), (3, "all-red"), (2, "green")):
            controller.tick(seconds)
            self.assertEqual(controller.phase, phase)
            self.assertLessEqual(list(controller.lights().values()).count("green"), 1)
        self.assertEqual(controller.active, "South")

    def test_manual_steps_keep_clearance(self):
        controller = Controller({"North": 10, "East": 5})
        controller.start()
        for phase in ("yellow", "all-red", "green"):
            controller.next_phase()
            self.assertEqual(controller.phase, phase)
        self.assertEqual(controller.active, "East")

    def test_empty_and_unavailable(self):
        controller = Controller({"North": 0})
        controller.start()
        self.assertEqual(controller.phase, "idle")
        self.assertIsNone(controller.choose())
        self.assertEqual(set(controller.lights()), set(DIRECTIONS))

    def test_waiting_target_beats_demand(self):
        controller = Controller({"North": 30, "South": 20, "East": 1},
                                Settings(10, 60, 3, 2, 60))
        controller.start()
        controller.elapsed = 61
        controller.last_served["South"] = 50
        self.assertEqual(controller.choose(exclude="North"), "East")
        controller.tick(controller.remaining)
        self.assertEqual(controller.phase, "yellow")
        controller.tick(3)
        self.assertEqual(controller.phase, "all-red")
        controller.tick(2)
        self.assertEqual(controller.active, "East")


if __name__ == "__main__":
    unittest.main()
