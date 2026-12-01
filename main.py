from src.testbench.sensor import Sensor
from src.testbench.test_bench import TestBench
from src.testbench.measurement import Measurement
import time


def results(input: Measurement):
    return f"Sensor Name: {input.sensor.sensor_id} |  Value: {input.value} | Unit: {input.unit} | TimeStamp: {input.timestamp}"


sens_1 = Sensor("TEMP-001", "Temperature", "C", "Bench 1")
sens_2 = Sensor("VOLT-001", "Voltage", "V", "Bench 2")

ben1 = TestBench("Bench1")

mes1 = Measurement(sens_1, 101)

mes2 = Measurement(sens_2, 1011)

mes3 = Measurement(sens_1, 1012)

mes4 = Measurement(sens_1, 111)

ben1.add_sensor(sens_1)
ben1.add_sensor(sens_2)

ben1.add_measurement(mes4)
ben1.add_measurement(mes3)
ben1.add_measurement(mes2)
ben1.add_measurement(mes1)

print(ben1.get_sensor_summary(sens_1))
"""for measurement in ben1.get_measurements_by_sensor(sens_1):
    print(results(measurement))
print("===========================================================")
for measurement in ben1.get_measurements_by_sensor(sens_2):
    print(results(measurement))
print("===========================================================")
for measurement in ben1.get_measurements_sorted():
    print(results(measurement))
print("===========================================================")
for measurement in ben1.get_measurements():
    print(results(measurement))"""
