import unittest

from Phase_6.energy_model.energy_model import calculate_energy


class TestEnergyModel(unittest.TestCase):

    def test_low_scenario_energy(self):
        result = calculate_energy(60, "P3", "low")
        self.assertEqual(result["total_energy_joules"], 1140.0)

    def test_nominal_scenario_energy(self):
        result = calculate_energy(60, "P3", "nominal")
        self.assertEqual(result["total_energy_joules"], 1560.0)

    def test_high_scenario_energy(self):
        result = calculate_energy(60, "P3", "high")
        self.assertEqual(result["total_energy_joules"], 1980.0)

    def test_p1_switch_classification(self):
        result = calculate_energy(60, "P1", "nominal")
        self.assertEqual(result["active_switches"], ["S1", "S4"])
        self.assertEqual(result["idle_switches"], ["S2", "S3"])

    def test_p2_switch_classification(self):
        result = calculate_energy(60, "P2", "nominal")
        self.assertEqual(result["active_switches"], ["S1", "S2", "S4"])
        self.assertEqual(result["idle_switches"], ["S3"])

    def test_p3_switch_classification(self):
        result = calculate_energy(60, "P3", "nominal")
        self.assertEqual(result["active_switches"], ["S1", "S3", "S4"])
        self.assertEqual(result["idle_switches"], ["S2"])

    def test_zero_duration_rejected(self):
        with self.assertRaises(ValueError):
            calculate_energy(0, "P3", "nominal")

    def test_negative_duration_rejected(self):
        with self.assertRaises(ValueError):
            calculate_energy(-10, "P3", "nominal")

    def test_invalid_path_rejected(self):
        with self.assertRaises(ValueError):
            calculate_energy(60, "P9", "nominal")

    def test_invalid_scenario_rejected(self):
        with self.assertRaises(ValueError):
            calculate_energy(60, "P3", "unknown")


if __name__ == "__main__":
    unittest.main(verbosity=2)
