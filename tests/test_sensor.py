from src.testbench.sensor import Sensor
import pytest

def test_sensor_creation():
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    assert sens.sensor_id == "TEMP-101"

@pytest.mark.parametrize("sensor_id", ["", "    ", None])
def test_sensor_rejects_invalid_ids(sensor_id):
    with pytest.raises(ValueError):
            Sensor(sensor_id, "Temperature", "Celsius", "Test Station A")

@pytest.mark.parametrize("sensor_id", ["", "    ", None])
def test_sensor_invalid_id_update(sensor_id):
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    with pytest.raises(ValueError):
        sens.sensor_id = sensor_id
    assert sens.sensor_id == "TEMP-101"

def test_sensor_id_strips_whitespace():
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    sens.sensor_id = "  TEMP-202  "
    assert sens.sensor_id == "TEMP-202"

def test_sensor_get_info():
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    assert sens.get_info() == "Sensor ID: TEMP-101 | Type: Temperature | Unit: Celsius | Location: Test Station A"