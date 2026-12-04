import unittest
from unittest.mock import patch
from src.testbench.test_run import TestRun
from src.testbench.test_config import TestConfig
from src.testbench.sensor import Sensor
from src.testbench.measurement import Measurement

class TestTestRun(unittest.TestCase):
    def test_execute_with_mocked_readings(self):
        sens = Sensor("T1", "Temperature", "C", "Bench 1")
        t_conf = TestConfig("Test1", sens, 3, 0.001, 22, 28)
        t_run = TestRun(t_conf)

        readings = iter([24.0, 29.0, 26.0])

        def mock_generate_reading():
            value = next(readings)
            measurement = Measurement(sens, value)
            t_run.measurements.append(measurement)
            return measurement
        
        with patch.object(t_run, "generate_reading") as m:
            
            m.side_effect = mock_generate_reading

            t_run.execute()

            self.assertFalse(t_run.overall_result) 
            self.assertEqual(len(t_run.measurements), 3)
            self.assertEqual(t_run.status, "COMPLETED")

if __name__ == "__main__":
    unittest.main()