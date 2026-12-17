from src.testbench.databasemanager import DatabaseManager
from src.testbench.sensor import Sensor
from src.testbench.config import TestConfig
from src.testbench.run import TestRun
from src.testbench.measurement import Measurement
import sqlite3
import pytest
from unittest.mock import patch


class MockConnection:
    def __init__(self, connection):
        self.connection = connection
        self.measurement_count = 0

    def execute(self, sql, params=()):
        if "INSERT INTO measurements" in sql:
            self.measurement_count += 1
            if self.measurement_count == 4:
                raise sqlite3.OperationalError("Simulated Database Failure")
        return self.connection.execute(sql, params)

    def rollback(self):
        return self.connection.rollback()

    def commit(self):
        return self.connection.commit()


def test_database_manager_connects_to_database(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    assert db.connection is not None
    db.close()
    assert db.connection is None


def test_database_manager_enables_foreign_keys(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    sql = """PRAGMA foreign_keys"""
    cursor = db.connection.execute(sql)
    result = cursor.fetchone()[0]
    db.close()
    assert result == 1


def test_database_manager_creates_tables(tmp_path):
    db_path = tmp_path / "Test.db"
    db: DatabaseManager = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sql = """
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    """

    expected_tables = {"sensors", "test_configs", "test_runs", "measurements"}
    result = db.connection.execute(sql).fetchall()
    actual_tables = {row[0] for row in result}
    db.close()
    assert actual_tables == expected_tables


def test_database_manager_add_sensor(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    sensor_id = db.add_sensor(sens)
    added_sensor = db.get_sensor(sensor_id)
    db.close()
    assert tuple(added_sensor) == ("TEMP-101", "Temperature", "Celsius", "Test Station A")


def test_database_manager_rejects_duplicate_sensor_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens)  # passes

    with pytest.raises(ValueError):

        db.add_sensor(sens)  # raises error

    db.close()


def test_database_manager_returns_none_for_missing_sensor(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    assert db.get_sensor(3) is None
    db.close()


def test_database_manager_get_all_sensors(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    sens2 = Sensor("TEMP-201", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    db.add_sensor(sens2)

    expected_list = [
        ("TEMP-101", "Temperature", "Celsius", "Test Station A"),
        ("TEMP-201", "Temperature", "Celsius", "Test Station A"),
    ]
    sensors_list = db.get_all_sensors()

    assert [tuple(row) for row in sensors_list] == expected_list
    db.close()


def test_database_manager_get_all_sensors_empty(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sensors_list = db.get_all_sensors()
    assert sensors_list == []
    db.close()


def test_database_manager_adds_test_config(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")

    db.add_sensor(sens1)

    config = TestConfig("Temperature Test", sens1, 10, 1.5, 20.0, 80.0, 10.0, 90.0)

    config_id = db.add_test_config(config)

    expected_config = db.get_test_config(config_id)

    assert tuple(expected_config) == (
        config_id,
        "Temperature Test",
        "TEMP-101",
        10,
        1.5,
        20.0,
        80.0,
        10.0,
        90.0,
    )
    db.close()


def test_database_manager_get_all_test_configs(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")

    sens2 = Sensor("TEMP-201", "Temperature", "Celsius", "Test Station A")

    db.add_sensor(sens1)
    db.add_sensor(sens2)

    config1 = TestConfig("Temperature Test", sens1, 10, 1.5, 20.0, 80.0, 10.0, 90.0)
    config2 = TestConfig("Temperature Test", sens2, 11, 1.5, 20.0, 80.0, 10.0, 90.0)

    config_id1 = db.add_test_config(config1)

    config_id2 = db.add_test_config(config2)

    actual_configs = set(db.get_all_test_configs())

    expected_configs = {
        (config_id1, "Temperature Test", "TEMP-101", 10, 1.5, 20.0, 80.0, 10.0, 90.0),
        (config_id2, "Temperature Test", "TEMP-201", 11, 1.5, 20.0, 80.0, 10.0, 90.0),
    }

    assert {tuple(row) for row in actual_configs} == expected_configs
    assert len(actual_configs) == 2
    db.close()


def test_database_manager_returns_none_for_missing_config(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    result = db.get_test_config(999)

    assert result is None
    db.close()


def test_database_manager_returns_existing_config_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")

    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 1.5, 20.0, 80.0, 10.0, 90.0)
    config2 = TestConfig("Temperature Test", sens1, 10, 1.5, 20.0, 80.0, 10.0, 90.0)

    config_id1 = db.get_or_create_test_config(config1)
    config_id2 = db.get_or_create_test_config(config2)

    assert config_id1 == config_id2
    db.close()


def test_database_manager_creates_config_for_different_settings(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")

    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 1.5, 20.0, 80.0, 10.0, 90.0)
    config2 = TestConfig("Temperature Test", sens1, 12, 1.5, 20.0, 80.0, 10.0, 90.0)

    config_id1 = db.get_or_create_test_config(config1)
    config_id2 = db.get_or_create_test_config(config2)
    assert config_id1 is not None
    assert config_id2 is not None
    assert config_id1 != config_id2
    assert len(db.get_all_test_configs()) == 2
    db.close()


def test_database_manager_rejects_test_config_with_invalid_sensor_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)

    with pytest.raises(sqlite3.IntegrityError):
        db.add_test_config(config1)
    db.close()


def test_database_manager_saves_test_run(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run = TestRun(config1)
    run.execute()
    run_id = db.save_test_run(run, config_id1)

    retrived_run = db.get_test_run(run_id)

    assert retrived_run[0] == run_id
    assert retrived_run[1] == config_id1
    assert retrived_run[2] == "COMPLETED"
    assert retrived_run[3] is not None  # start time
    assert retrived_run[4] is not None  # end time
    assert retrived_run[5] in (0, 1)
    db.close()


def test_database_manager_get_all_test_runs(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    for i in range(3):
        run = TestRun(config1)
        run.execute()
        db.save_test_run(run, config_id1)

    retrieved_runs = db.get_all_test_runs()

    assert len(retrieved_runs) == 3
    assert all(retrieved_runs[i][0] < retrieved_runs[i + 1][0] for i in range(2))
    assert all(retrieved_runs[i][1] == config_id1 for i in range(3))
    db.close()


def test_database_manager_get_all_test_runs_empty(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    result = db.get_all_test_runs()

    assert result == []
    db.close()


def test_database_manager_saves_run_measurements(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run = TestRun(config1)
    run.execute()
    run_id = db.save_test_run(run, config_id1)

    saved_measurements = db.get_all_measurements()

    assert len(saved_measurements) == 10
    assert all(mes[1] == run_id for mes in saved_measurements)
    db.close()


def test_database_manager_rolls_back_failed_test_run(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    mock_connection = MockConnection(db.connection)

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run = TestRun(config1)
    run.execute()

    with patch.object(db, "connection", mock_connection):
        with pytest.raises(sqlite3.OperationalError):
            db.save_test_run(run, config_id1)

    assert db.get_test_run(1) is None
    assert db.get_all_measurements() == []
    db.close()


def test_database_manager_returns_none_for_missing_run(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    result = db.get_test_run(999)

    assert result is None
    db.close()


def test_database_manager_rejects_run_with_invalid_config_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)

    run = TestRun(config1)
    run.execute()
    with pytest.raises(sqlite3.IntegrityError):
        db.save_test_run(run, 999)
    db.close()


def test_database_manager_does_not_save_run_with_invalid_config_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)

    run = TestRun(config1)
    run.execute()
    with pytest.raises(sqlite3.IntegrityError):
        db.save_test_run(run, 999)
    assert db.get_test_run(1) is None
    assert db.get_all_measurements() == []
    db.close()


def test_database_manager_adds_measurement(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run = TestRun(config1)
    run.execute()
    run_id = db.save_test_run(run, config_id1)

    meas1 = Measurement(sens1, 20)

    measurement_id = db.add_measurement(run_id, meas1)

    result = db.get_measurement(measurement_id)

    assert tuple(result) == (
        measurement_id,
        run_id,
        meas1.value,
        sens1.unit,
        meas1.timestamp.isoformat(timespec="seconds"),
    )
    db.close()


def test_database_manager_returns_none_for_missing_measurement(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    result = db.get_measurement(999)
    assert result is None
    db.close()


def test_database_manager_get_all_measurements(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run = TestRun(config1)
    run.execute()
    run_id = db.save_test_run(run, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 22)

    db.add_measurement(run_id, meas1)
    db.add_measurement(run_id, meas2)
    db.add_measurement(run_id, meas3)

    saved_measurements = db.get_all_measurements()

    assert len(saved_measurements) == 13
    assert all(mes[1] == run_id for mes in saved_measurements)
    db.close()


def test_database_manager_get_all_measurements_empty(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    result = db.get_all_measurements()

    assert result == []
    db.close()


def test_database_manager_rejects_measurement_with_invalid_run_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    meas1 = Measurement(sens1, 20)

    with pytest.raises(sqlite3.IntegrityError):
        db.add_measurement(999, meas1)
    db.close()


def test_database_manager_get_measurements_by_run_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run1 = TestRun(config1)
    run1.execute()
    run_id1 = db.save_test_run(run1, config_id1)

    run2 = TestRun(config1)
    run2.execute()
    run_id2 = db.save_test_run(run2, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)

    db.add_measurement(run_id1, meas1)
    db.add_measurement(run_id1, meas2)

    retrieved_measurements = db.get_measurements_by_run_id(run_id1)

    assert run_id1 != run_id2
    assert len(retrieved_measurements) == 12
    assert all(
        retrieved_measurements[i][0] < retrieved_measurements[i + 1][0]
        for i in range(len(retrieved_measurements) - 1)
    )
    assert all(mes[1] == run_id1 for mes in retrieved_measurements)
    db.close()


def test_database_manager_returns_empty_measurements_for_missing_run(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    result = db.get_measurements_by_run_id(999)

    assert result == []
    db.close()


def test_database_manager_returns_empty_measurements_for_run_without_measurements(
    tmp_path,
):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run1 = TestRun(config1)
    run_id1 = db.save_test_run(run1, config_id1)

    result = db.get_measurements_by_run_id(run_id1)

    assert result == []
    db.close()


def test_database_manager_keeps_measurements_separate_between_runs(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run1 = TestRun(config1)
    run_id1 = db.save_test_run(run1, config_id1)

    run2 = TestRun(config1)
    run_id2 = db.save_test_run(run2, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 30)
    meas4 = Measurement(sens1, 31)

    db.add_measurement(run_id1, meas1)
    db.add_measurement(run_id1, meas2)

    db.add_measurement(run_id2, meas3)
    db.add_measurement(run_id2, meas4)

    result1 = db.get_measurements_by_run_id(run_id1)
    result2 = db.get_measurements_by_run_id(run_id2)

    assert len(result1) == 2
    assert len(result2) == 2
    assert all(mes[1] == run_id1 for mes in result1)
    assert all(mes[1] == run_id2 for mes in result2)
    assert result1[0][2] == meas1.value
    assert result1[1][2] == meas2.value
    assert result2[0][2] == meas3.value
    assert result2[1][2] == meas4.value
    db.close()

def test_database_manager_get_measurements_with_sensor_by_run_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run1 = TestRun(config1)
    run_id = db.save_test_run(run1, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 30)

    meas1_id = db.add_measurement(run_id, meas1)
    meas2_id = db.add_measurement(run_id, meas2)
    meas3_id = db.add_measurement(run_id, meas3)

    result = db.get_measurements_with_sensor_by_run_id(run_id)

    expected = [
        (meas1_id, meas1.value, meas1.timestamp.isoformat(timespec="seconds"), sens1.sensor_id, sens1.sensor_type, sens1.unit, sens1.location),
        (meas2_id, meas2.value, meas2.timestamp.isoformat(timespec="seconds"), sens1.sensor_id, sens1.sensor_type, sens1.unit, sens1.location),
        (meas3_id, meas3.value, meas3.timestamp.isoformat(timespec="seconds"), sens1.sensor_id, sens1.sensor_type, sens1.unit, sens1.location)
    ]

    assert [tuple(row) for row in result] == expected
    db.close()

def test_database_manager_returns_empty_joined_measurements_for_run_without_measurements(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run1 = TestRun(config1)
    run_id = db.save_test_run(run1, config_id1)

    result = db.get_measurements_with_sensor_by_run_id(run_id)

    assert result == []
    db.close()

def test_database_manager_keeps_joined_measurements_separate_between_runs(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run1 = TestRun(config1)
    run_id = db.save_test_run(run1, config_id1)

    run2 = TestRun(config1)
    run_id2 = db.save_test_run(run2, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 30)
    meas4 = Measurement(sens1, 24)
    meas5 = Measurement(sens1, 33)

    meas1_id = db.add_measurement(run_id, meas1)
    meas2_id = db.add_measurement(run_id, meas2)
    meas3_id = db.add_measurement(run_id, meas3)
    meas4_id = db.add_measurement(run_id2, meas4)
    meas5_id = db.add_measurement(run_id2, meas5)

    result = db.get_measurements_with_sensor_by_run_id(run_id)

    expected = [
        (meas1_id, meas1.value, meas1.timestamp.isoformat(timespec="seconds"), sens1.sensor_id, sens1.sensor_type, sens1.unit, sens1.location),
        (meas2_id, meas2.value, meas2.timestamp.isoformat(timespec="seconds"), sens1.sensor_id, sens1.sensor_type, sens1.unit, sens1.location),
        (meas3_id, meas3.value, meas3.timestamp.isoformat(timespec="seconds"), sens1.sensor_id, sens1.sensor_type, sens1.unit, sens1.location)
    ]

    assert [tuple(row) for row in result] == expected
    db.close()

def test_database_manager_orders_joined_measurements_by_id(tmp_path):
    db_path = tmp_path / "Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)

    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run1 = TestRun(config1)
    run_id = db.save_test_run(run1, config_id1)

    meas1 = Measurement(sens1, 20)
    meas2 = Measurement(sens1, 21)
    meas3 = Measurement(sens1, 30)

    db.add_measurement(run_id, meas1)
    db.add_measurement(run_id, meas2)
    db.add_measurement(run_id, meas3)

    result = db.get_measurements_with_sensor_by_run_id(run_id)
    result = [tuple(row) for row in result]
    assert result[0][0] < result[1][0] < result[2][0]
    db.close()