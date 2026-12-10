import pytest
from src.testbench.measurement import Measurement
from src.testbench.sensor import Sensor
from datetime import datetime

def test_measurement_creation():
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    mes = Measurement(sens, 25.5)

    assert mes.value == 25.5
    assert mes.sensor == sens
    assert mes.unit == "Celsius"
    assert mes.timestamp is not None

def test_measurement_rejects_invalid_sensor():
    with pytest.raises(TypeError):
        Measurement("sens", 25.5)

@pytest.mark.parametrize("value", ["", True, None])
def test_measurement_rejects_invalid_value(value):
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    with pytest.raises(TypeError):
        Measurement(sens, value)

@pytest.mark.parametrize("value", [25, 25.5, -10.2])
def test_measurement_accepts_int_and_float(value):
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    mes = Measurement(sens, value)
    assert mes.value == value

def test_measurement_timestamp_is_datetime():
    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    mes = Measurement(sens, 25)
    assert isinstance(mes.timestamp, datetime) 