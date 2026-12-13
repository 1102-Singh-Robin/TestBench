from src.testbench.bench import TestBench
from src.testbench.sensor import Sensor
from src.testbench.measurement import Measurement
import pytest
from datetime import datetime, timedelta
def test_bench_initializes_with_empty_collections():
    bench1 = TestBench("Test Bench 1")
    assert bench1.bench_name == "Test Bench 1"
    assert bench1.measurements == []
    assert bench1.sensors == []

def test_bench_adds_sensor():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    bench1.add_sensor(sens1)
    assert len(bench1.sensors) == 1
    assert sens1 == bench1.sensors[-1]

@pytest.mark.parametrize("sensor", [1, "s", None, "  ", True])
def test_bench_add_invalid_sensor(sensor):
    bench1 = TestBench("Test Bench 1")
    with pytest.raises(TypeError):
        bench1.add_sensor(sensor)

def test_bench_rejects_sensor_with_duplicate_id():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    sens2 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    bench1.add_sensor(sens1)
    with pytest.raises(ValueError):
        bench1.add_sensor(sens2)

def test_bench_get_sensors():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    sens2 = Sensor("TEMP-201", "Temperature", "Celsius", "Test Station 1")
    bench1.add_sensor(sens1)
    bench1.add_sensor(sens2)
    result = bench1.get_sensors()
    assert len(result) == 2
    assert sens1 in result
    assert sens2 in result

def test_bench_get_sensors_empty():
    bench1 = TestBench("Test Bench 1")
    result = bench1.get_sensors()
    assert result == []

def test_bench_add_measurement():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    bench1.add_sensor(sens1)
    mes1 = Measurement(sens1, 25)

    bench1.add_measurement(mes1)
    assert len(bench1.measurements) == 1
    assert mes1 == bench1.measurements[-1]

@pytest.mark.parametrize("measurement", ["one", "", "  ", None, True])
def test_bench_rejects_invalid_measurement(measurement):
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    bench1.add_sensor(sens1)
    with pytest.raises(TypeError):
        bench1.add_measurement(measurement)

def test_bench_rejects_measurement_with_unassociated_sensor():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    mes1 = Measurement(sens1, 25)
    with pytest.raises(ValueError):
        bench1.add_measurement(mes1)

def test_bench_get_measurements():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    bench1.add_sensor(sens1)

    mes1 = Measurement(sens1, 25)
    mes2 = Measurement(sens1, 26)

    bench1.add_measurement(mes1)
    bench1.add_measurement(mes2)

    result = bench1.get_measurements()
    assert len(result) == 2
    assert result[0] == mes1
    assert result[1] == mes2

def test_bench_get_measurements_empty():
    bench1 = TestBench("Test Bench 1")
    assert bench1.get_measurements() == []

def test_bench_get_measurements_by_sensor():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    sens2 = Sensor("TEMP-201", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)
    bench1.add_sensor(sens2)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens2, 30)

    bench1.add_measurement(meas1)
    bench1.add_measurement(meas2)
    bench1.add_measurement(meas3)

    result = bench1.get_measurements_by_sensor(sens1)

    assert len(result) == 2
    assert meas1 in result
    assert meas2 in result
    assert meas3 not in result

@pytest.mark.parametrize("sensor", [1, "s", None, "  ", True])
def test_bench_get_measurements_by_invalid_sensor(sensor):
    bench1 = TestBench("Test Bench 1")
    with pytest.raises(TypeError):
        bench1.get_measurements_by_sensor(sensor)

def test_bench_get_measurements_by_unassociated_sensor():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    with pytest.raises(ValueError):
        bench1.get_measurements_by_sensor(sens1)

def test_bench_get_measurements_sorted():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)
    start_time = datetime(2026, 12, 12, 10, 0, 0)
    meas1 = Measurement(sens1, 20)
    meas1.timestamp = start_time
    meas2 = Measurement(sens1, 21)
    meas2.timestamp = start_time + timedelta(seconds=5)
    meas3 = Measurement(sens1, 30)
    meas3.timestamp = start_time + timedelta(seconds=10)

    bench1.add_measurement(meas2)
    bench1.add_measurement(meas1)
    bench1.add_measurement(meas3)

    mes_list = iter([meas1, meas2, meas3])

    result_list= bench1.get_measurements_sorted()

    for result in result_list:
       assert result == next(mes_list)

def test_bench_get_measurements_statistics():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 30)

    bench1.add_measurement(meas2)
    bench1.add_measurement(meas1)
    bench1.add_measurement(meas3)

    result = bench1.get_measurements_statistics(sens1)

    assert result == {
                    "Minimum" : 20,
                    "Maximum" : 30,
                    "Average" : 23.667}

def test_bench_rejects_get_measurements_statistics_without_measurements():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)

    with pytest.raises(ValueError):
        bench1.get_measurements_statistics(sens1)

def test_bench_get_sensor_summary():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 30)

    bench1.add_measurement(meas2)
    bench1.add_measurement(meas1)
    bench1.add_measurement(meas3)

    measurements = bench1.get_measurements_sorted()

    result = bench1.get_sensor_summary(sens1)

    assert result == {
            "Sensor ID" : "TEMP-101",
            "Sensor Type" : "Temperature",
            "Unit" : "Celsius",
            "Measurement Count" : 3,
            "Minimum" : 20,
            "Maximum" : 30,
            "Average" : 23.667,
            "First Reading" : measurements[0].timestamp,
            "Last Reading" : measurements[-1].timestamp
        }

def test_bench_get_measurements_statistics_rejects_unassociated_sensor():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    with pytest.raises(ValueError):
        bench1.get_measurements_statistics(sens1)

def test_bench_get_sensor_measurements_analysis():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)

    meas1 = Measurement(sens1, 24)
    meas2 = Measurement(sens1, 26)
    meas3 = Measurement(sens1, 27)
    meas4 = Measurement(sens1, 25)
    meas5 = Measurement(sens1, 27)

    bench1.add_measurement(meas1)
    bench1.add_measurement(meas2)
    bench1.add_measurement(meas3)
    bench1.add_measurement(meas4)
    bench1.add_measurement(meas5)

    result = bench1.get_sensor_measurements_analysis(sens1)
    expected_keys = {'Minimum', 
                        'Maximum', 
                        'Mean', 
                        'Median', 
                        'Variance', 
                        'Standard Deviation'
                        }

    assert result["Minimum"] == 24
    assert result["Maximum"] == 27
    assert set(result.keys()) == expected_keys
    assert result["Mean"] == pytest.approx(25.8) 
    assert result["Median"] == 26
    assert result["Variance"] == pytest.approx(1.36)
    assert result["Standard Deviation"] == pytest.approx(1.1661903789690602)

def test_bench_get_sensor_measurements_analysis_empty():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)

    with pytest.raises(ValueError):
        bench1.get_sensor_measurements_analysis(sens1)

def test_bench_get_sensor_measurements_analysis_multiple_sensors():
    bench1 = TestBench("Test Bench 1")
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station 1")
    sens2 = Sensor("TEMP-201", "Temperature", "Celsius", "Test Station 1")

    bench1.add_sensor(sens1)
    bench1.add_sensor(sens2)

    meas1 = Measurement(sens1, 24)
    meas2 = Measurement(sens1, 26)
    meas3 = Measurement(sens1, 27)
    meas4 = Measurement(sens1, 25)
    meas5 = Measurement(sens1, 27)
    meas6 = Measurement(sens2, 30)
    meas7 = Measurement(sens2, 32)

    bench1.add_measurement(meas1)
    bench1.add_measurement(meas2)
    bench1.add_measurement(meas3)
    bench1.add_measurement(meas4)
    bench1.add_measurement(meas5)
    bench1.add_measurement(meas6)
    bench1.add_measurement(meas7)

    result = bench1.get_sensor_measurements_analysis(sens1)
    expected_keys = {'Minimum', 
                        'Maximum', 
                        'Mean', 
                        'Median', 
                        'Variance', 
                        'Standard Deviation'
                        }

    assert result["Minimum"] == 24
    assert result["Maximum"] == 27
    assert set(result.keys()) == expected_keys
    assert result["Mean"] == pytest.approx(25.8) 
    assert result["Median"] == 26
    assert result["Variance"] == pytest.approx(1.36)
    assert result["Standard Deviation"] == pytest.approx(1.1661903789690602)