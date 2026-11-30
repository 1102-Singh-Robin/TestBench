from src.testbench.sensor import Sensor

sens_1 = Sensor("TEMP-001", "Temperature", "C", "Bench 1")
sens_2 = Sensor("VOLT-001", "Voltage", "V", "Bench 2")

# Test 1: Valid sensor ID
try:
    sens_1.sensor_id = "TEMP-002"
    print("Test 1 Passed:", sens_1.sensor_id)
except ValueError as e:
    print("Test 1 Failed:", e)

# Test 2: Sensor ID with whitespace
try:
    sens_1.sensor_id = "   TEMP-003   "
    print("Test 2 Passed:", sens_1.sensor_id)
except ValueError as e:
    print("Test 2 Failed:", e)

# Test 3: Empty string
try:
    sens_1.sensor_id = ""
    print("Test 3 Failed: Empty string was accepted")
except ValueError as e:
    print("Test 3 Passed:", e)

# Test 4: Integer
try:
    sens_1.sensor_id = 123
    print("Test 4 Failed: Integer was accepted")
except ValueError as e:
    print("Test 4 Passed:", e)



