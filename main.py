from src.testbench.sensor import Sensor
from src.testbench.test_bench import TestBench

sens_1 = Sensor("TEMP-001", "Temperature", "C", "Bench 1")
sens_2 = Sensor("VOLT-001", "Voltage", "V", "Bench 2")

test_bench1 = TestBench("Bench 1")

test_bench1.add_sensor(sens_1)
test_bench1.add_sensor(sens_2)

list_of_sensors = test_bench1.get_sensors()

for sensor in list_of_sensors:
    print(sensor.get_info())