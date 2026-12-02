from src.testbench.sensor import Sensor
from src.testbench.test_bench import TestBench
from src.testbench.measurement import Measurement
from src.testbench.test_config import TestConfig
from src.testbench.test_run import TestRun
import time


def results(input: Measurement):
    return f"Sensor Name: {input.sensor.sensor_id} |  Value: {input.value} | Unit: {input.unit} | TimeStamp: {input.timestamp}"


sens_1 = Sensor("TEMP-001", "Temperature", "C", "Bench 1")
sens_2 = Sensor("VOLT-001", "Voltage", "V", "Bench 2")

tc = TestConfig("Temp Test", sens_1, 3, 1, 22, 28)

tr = TestRun(tc)

tr.execute()

print(f"Status: {tr.status} | Number of Measurements: {len(tr.measurements)} | Start Time: {tr.start_time} | End Time: {tr.end_time}")

for m in tr.measurements:
    print(results(m))

print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
print("")

try:
    tc.lower_limit = 25
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")
except Exception as e:
    print("Error1: ", e)
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")

try:
    tc.lower_limit = 30
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")
except Exception as e:
    print("Error2: ", e)
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")

try:
    tc.upper_limit = 35
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")
except Exception as e:
    print("Error3: ", e)
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")

try:
    tc.upper_limit = 20
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")
except Exception as e:
    print("Error4: ", e)
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")

try:
    tc.lower_limit = True
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")
except Exception as e:
    print("Error5: ", e)
    print(f"Lower: {tc.lower_limit} | Upper: {tc.upper_limit}")
    print("")