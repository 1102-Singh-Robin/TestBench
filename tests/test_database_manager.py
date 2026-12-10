from src.testbench.databasemanager import DatabaseManager
from src.testbench.sensor import Sensor
from src.testbench.config import TestConfig
from src.testbench.run import TestRun
import sqlite3
import pytest
from unittest.mock import Mock, patch

def test_database_manager_connects_to_database(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    assert db.connection is not None
    db.close()
    assert db.connection is None

def test_database_manager_enables_foreign_keys(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    sql = '''PRAGMA foreign_keys'''
    cursor = db.connection.execute(sql)
    result = cursor.fetchone()[0]
    db.close()
    assert result == 1

def test_database_manager_creates_tables(tmp_path):
    db_path = tmp_path/"Test.db"
    db : DatabaseManager = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sql = '''
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    '''

    expected_tables = {'sensors', 'test_configs', 'test_runs','measurements'}
    result = db.connection.execute(sql).fetchall()
    actual_tables = {row[0] for row in result}
    db.close()
    assert actual_tables == expected_tables

def test_database_manager_add_sensor(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    sensor_id = db.add_sensor(sens)
    added_sensor = db.get_sensor(sensor_id)
    db.close()
    assert added_sensor == ("TEMP-101", "Temperature", "Celsius", "Test Station A")

def test_database_manager_rejects_duplicate_sensor_id(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sens = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens) #passes

    with pytest.raises(ValueError):
        
        db.add_sensor(sens) #raises error

    db.close()

def test_database_manager_returns_none_for_missing_sensor(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    assert db.get_sensor(3) is None
    db.close()

def test_database_manager_get_all_sensors(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()
    
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    sens2 = Sensor("TEMP-201", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1) 
    db.add_sensor(sens2)

    expected_list = [("TEMP-101", "Temperature", "Celsius", "Test Station A"), ("TEMP-201", "Temperature", "Celsius", "Test Station A")]
    sensors_list = db.get_all_sensors()

    assert sensors_list == expected_list
    db.close()

def test_database_manager_get_all_sensors_empty(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()

    sensors_list = db.get_all_sensors()
    assert sensors_list == []
    db.close()

def test_database_manager_adds_test_config(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()
    
    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")

    db.add_sensor(sens1)

    config = TestConfig("Temperature Test", sens1, 10, 1.5, 20.0, 80.0, 10.0, 90.0)

    config_id = db.add_test_config(config)

    expected_config = db.get_test_config(config_id)

    assert expected_config == (config_id, "Temperature Test", "TEMP-101", 10, 1.5, 20.0, 80.0, 10.0, 90.0)
    db.close()

def test_database_manager_get_all_test_configs(tmp_path):
    db_path = tmp_path/"Test.db"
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

    expected_configs = {(config_id1, "Temperature Test", "TEMP-101", 10, 1.5, 20.0, 80.0, 10.0, 90.0), (config_id2, "Temperature Test", "TEMP-201", 11, 1.5, 20.0, 80.0, 10.0, 90.0)}

    assert actual_configs == expected_configs
    assert len(actual_configs) == 2
    db.close()

def test_database_manager_returns_none_for_missing_config(tmp_path):
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()
    
    result = db.get_test_config(999)

    assert result is None
    db.close()

def test_database_manager_returns_existing_config_id(tmp_path):
    db_path = tmp_path/"Test.db"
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
    db_path = tmp_path/"Test.db"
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

def test_database_manager_saves_test_run(tmp_path):
    db_path = tmp_path/"Test.db"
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
    assert retrived_run[3] is not None #start time
    assert retrived_run[4] is not None #end time
    assert retrived_run[5] in (0, 1)

def test_database_manager_saves_run_measurements(tmp_path):
    db_path = tmp_path/"Test.db"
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
    db_path = tmp_path/"Test.db"
    db = DatabaseManager(db_path)
    db.connect()
    db.create_tables()
    original_execute = db.connection.execute

    def mock_execute(sql, params=()):
        if "INSERT INTO measurements" in sql:
            raise sqlite3.OperationalError("Simulated database failure")
        return original_execute(sql, params)

    sens1 = Sensor("TEMP-101", "Temperature", "Celsius", "Test Station A")
    db.add_sensor(sens1)
    config1 = TestConfig("Temperature Test", sens1, 10, 0.01, 20.0, 80.0, 10.0, 90.0)
    config_id1 = db.get_or_create_test_config(config1)

    run = TestRun(config1)
    run.execute()

    with patch.object(db, "connection") as mock_connection:
        mock_connection.execute.side_effect = mock_execute
        with pytest.raises(sqlite3.OperationalError):
            db.save_test_run(run, config_id1)
    db.close()
