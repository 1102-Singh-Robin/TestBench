import unittest
from unittest.mock import patch
from src.testbench.test_run import TestRun
from src.testbench.test_config import TestConfig
from src.testbench.sensor import Sensor
from src.testbench.measurement import Measurement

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

if __name__ == "__main__":
    unittest.main()