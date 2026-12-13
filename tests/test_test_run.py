import unittest
from unittest.mock import patch
from src.testbench.run import TestRun
from src.testbench.config import TestConfig
from src.testbench.sensor import Sensor
from src.testbench.measurement import Measurement
import numpy as np
class TestTestRun(unittest.TestCase):
    def setUp(self):
        self.sens = Sensor("T1", "Temperature", "C", "Bench 1")
        self.t_conf = TestConfig("Test1", self.sens, 5, 0.001, 22, 28, 15, 40)
        self.t_run = TestRun(self.t_conf)
        self.readings = []

    def _mock_generate_reading(self):
        value = next(self.readings)
        measurement = Measurement(self.sens, value)
        self.t_run.measurements.append(measurement)
        return measurement

    def assert_run_result(self, expected_result, expected_count, expected_status):
        self.assertEqual(self.t_run.overall_result, expected_result) 
        self.assertEqual(len(self.t_run.measurements), expected_count)
        self.assertEqual(self.t_run.status, expected_status)
        self.assertIsNotNone(self.t_run.end_time)
    
    def test_execute_with_mocked_readings_aborted(self):
        self.readings = iter([24, 26, 42, 25, 27])

        with patch.object(self.t_run, "generate_reading") as m:
            m.side_effect = self._mock_generate_reading
            self.t_run.execute()

            self.assert_run_result(False, 3, "ABORTED")


    def test_execute_with_mocked_readings_completed(self):
            self.readings = iter([24, 26, 27, 25, 27])
    
            with patch.object(self.t_run, "generate_reading") as m:
                m.side_effect = self._mock_generate_reading
                self.t_run.execute()
    
                self.assert_run_result(True, 5, "COMPLETED")

    def test_execute_with_mocked_readings_aborted_lower_limit(self):
            self.readings = iter([24, 26, 12, 25, 27])
    
            with patch.object(self.t_run, "generate_reading") as m:
                m.side_effect = self._mock_generate_reading
                self.t_run.execute()
    
                self.assert_run_result(False, 3, "ABORTED")

    def test_get_measurements_analysis(self):
        self.readings = iter([24, 26, 27, 25, 27])

        with patch.object(self.t_run, "generate_reading") as m:
            m.side_effect = self._mock_generate_reading
            self.t_run.execute()

        expected_keys = {'Minimum', 
                    'Maximum', 
                    'Mean', 
                    'Median', 
                    'Variance', 
                    'Standard Deviation'
                    }

        result = self.t_run.get_measurements_analysis()
        self.assertEqual(set(result.keys()), expected_keys)
        self.assertEqual(result["Minimum"], 24)
        self.assertEqual(result["Maximum"], 27)
        self.assertAlmostEqual(result["Mean"], 25.8)
        self.assertEqual(result["Median"], 26)
        self.assertAlmostEqual(result["Variance"], 1.36)
        self.assertAlmostEqual(result["Standard Deviation"], 1.1661903789690602)

    def test_get_measurements_analysis_empty(self):
        with self.assertRaises(ValueError):
            self.t_run.get_measurements_analysis()

if __name__ == "__main__":
    unittest.main()