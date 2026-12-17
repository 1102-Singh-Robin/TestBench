from src.testbench.application import Application
from src.testbench.databasemanager import DatabaseManager
from src.testbench.csv_exporter import CSVExporter
from src.testbench.sensor import Sensor
from src.testbench.config import TestConfig
from src.testbench.run import TestRun
from src.testbench.measurement import Measurement
import csv
import pytest

def test_application_initialize_with_dependencies(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    db = DatabaseManager(tmp_path/"Test.db")

    app = Application(db, exp)

    assert app.csv_exporter == exp
    assert app.database_manager == db

@pytest.mark.parametrize("db, exp", [
    ("db", CSVExporter("abc.csv")),
    (DatabaseManager("Test.db"), "exp"),
    ("db", "exp")
])
def test_application_rejects_initialize_with_invalid_dependencies(db, exp):
    with pytest.raises(TypeError):
        Application(db, exp)

def test_application_get_run_measurements(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    db = DatabaseManager(tmp_path/"Test.db")

    app = Application(db, exp)
    
    app.database_manager.connect()
    app.database_manager.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    app.database_manager.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = app.database_manager.get_or_create_test_config(config1)

    run = TestRun(config1)
    run_id = app.database_manager.save_test_run(run, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 22)

    app.database_manager.add_measurement(run_id, meas1)
    app.database_manager.add_measurement(run_id, meas2)
    app.database_manager.add_measurement(run_id, meas3)

    measurements = app.get_run_measurements(run_id)

    expected = iter([meas1, meas2, meas3])

    assert len(measurements) == 3

    for measurement in measurements:
        next_expected = next(expected)
        assert isinstance(measurement, Measurement)
        assert isinstance(measurement.sensor, Sensor)
        assert measurement.sensor.sensor_id == next_expected.sensor.sensor_id
        assert measurement.sensor.sensor_type == next_expected.sensor.sensor_type
        assert measurement.sensor.location == next_expected.sensor.location
        assert measurement.value == next_expected.value
        assert measurement.unit == next_expected.unit
        assert measurement.timestamp == next_expected.timestamp.replace(microsecond=0)

    app.database_manager.close()

def test_application_get_run_measurements_empty(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    db = DatabaseManager(tmp_path/"Test.db")

    app = Application(db, exp)
    
    app.database_manager.connect()
    app.database_manager.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    app.database_manager.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = app.database_manager.get_or_create_test_config(config1)

    run = TestRun(config1)
    run_id = app.database_manager.save_test_run(run, config_id1)

    measurements = app.get_run_measurements(run_id)

    assert measurements == []
    app.database_manager.close()

def test_application_get_run_measurements_for_nonexistent_run(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    db = DatabaseManager(tmp_path/"Test.db")

    app = Application(db, exp)
    
    app.database_manager.connect()
    app.database_manager.create_tables()

    with pytest.raises(ValueError):
        app.get_run_measurements(999)

    app.database_manager.close()

def test_application_export_run_to_csv(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    db = DatabaseManager(tmp_path/"Test.db")

    app = Application(db, exp)
    
    app.database_manager.connect()
    app.database_manager.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    app.database_manager.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = app.database_manager.get_or_create_test_config(config1)

    run = TestRun(config1)
    run_id = app.database_manager.save_test_run(run, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 22)

    app.database_manager.add_measurement(run_id, meas1)
    app.database_manager.add_measurement(run_id, meas2)
    app.database_manager.add_measurement(run_id, meas3)

    app.export_run_to_csv(run_id)
    expected_list = [
            ["Sensor ID" ,"Sensor Type", "Value", "Unit","Timestamp"],
            ["TEMP-101", "Temperature", str(float(meas1.value)), "Celsius", str(meas1.timestamp.isoformat(timespec="seconds"))],
            ["TEMP-101", "Temperature", str(float(meas2.value)), "Celsius", str(meas2.timestamp.isoformat(timespec="seconds"))],
            ["TEMP-101", "Temperature", str(float(meas3.value)), "Celsius", str(meas3.timestamp.isoformat(timespec="seconds"))],
        ]

    with open(exp.file_path, "r", newline="") as file:
        reader = csv.reader(file)
        for exp_l in expected_list:
            assert exp_l == next(reader)

        with pytest.raises(StopIteration):
            next(reader)

    app.database_manager.close()

def test_application_export_run_to_csv_empty(tmp_path):
    exp = CSVExporter(tmp_path/"abc.csv")
    db = DatabaseManager(tmp_path/"Test.db")

    app = Application(db, exp)
    
    app.database_manager.connect()
    app.database_manager.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    app.database_manager.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = app.database_manager.get_or_create_test_config(config1)

    run = TestRun(config1)
    run_id = app.database_manager.save_test_run(run, config_id1)

    app.export_run_to_csv(run_id)

    expected = ["Sensor ID" ,"Sensor Type", "Value", "Unit","Timestamp"]
             

    with open(exp.file_path, "r", newline="") as file:
        reader = csv.reader(file)
        assert expected == next(reader)

        with pytest.raises(StopIteration):
                    next(reader)
                    
    app.database_manager.close()