from src.testbench.sensor import Sensor
from src.testbench.measurement import Measurement

sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
meas1 = Measurement(sens1, 20)

print(meas1.sensor, meas1.value, meas1.unit, meas1.timestamp)