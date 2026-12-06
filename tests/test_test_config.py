import unittest
from src.testbench.sensor import Sensor
from src.testbench.test_config import TestConfig

class TestTestConfig(unittest.TestCase):
    def test_safety_limits(self):
        sens = Sensor("TEMP-101", "Temperature", "C", "Bench 1")

        
        t_conf = TestConfig("Test-1", sens, 5, 0.01, 22, 28, 15, 40)
        self.assertEqual(t_conf.safety_upper_limit, 40)

        with self.assertRaises(ValueError):
            t_conf1 = TestConfig("Test-2", sens, 5, 0.01, 30, 20, 15, 40)

        with self.assertRaises(ValueError):
            t_conf2 = TestConfig("Test-3", sens, 5, 0.01, 22, 28, 25, 40)

        with self.assertRaises(ValueError):
            t_conf3 = TestConfig("Test-4", sens, 5, 0.01, 22, 28, 15, 25)

    def test_invalid_limit_update_preserves_old_value(self):
        sens = Sensor("TEMP-101", "Temperature", "C", "Bench 1")
        config = TestConfig("Test-1", sens, 5, 0.01, 22, 28, 15, 40)

        with self.assertRaises(ValueError):
            config.upper_limit = 20

        self.assertEqual(config.upper_limit, 28)

if __name__ == "__main__":
    unittest.main()