from src.testbench.sensor import Sensor
from src.testbench.bench import TestBench
from src.testbench.measurement import Measurement
from src.testbench.config import TestConfig
from src.testbench.run import TestRun
from src.testbench.databasemanager import DatabaseManager
import time
import sqlite3

db = DatabaseManager("testbench.db")
try:
    db.connect()
    db.create_tables()
    print(db.connection.execute('''
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ''').fetchall())
    
    sens = Sensor("TEMP-101", "Temperature", "C", "Bench 1")
    
    """sens1 = Sensor("TEMP-201", "Temperature", "C", "Bench 1")
    sens2 = Sensor("TEMP-301", "Temperature", "C", "Bench 1")"""

    print(db.add_sensor(sens))
    """print(db.add_sensor(sens))
    print(db.sensor_exists("TEMP-301"))
    print(db.add_sensor(sens1))"""

    #print(db.get_all_sensors())
except Exception as e:
    print(e)

try:
    config = TestConfig("Temperature Test", sens, 10, 1.5, 20.0, 80.0, 10.0, 90.0)
    config1 = TestConfig("Temperature Test", sens, 10, 1.5, 20.0, 80.0, 10.0, 90.0)
    config2 = TestConfig("Temperature Test", sens, 9, 1.5, 20.0, 80.0, 10.0, 90.0)
    config_id = db.get_or_create_test_config(config)
    print("Inserted Configuration ID: ", config_id)

    config_id = db.get_or_create_test_config(config1)
    print("Inserted Configuration ID: ", config_id)

    config_id = db.get_or_create_test_config(config2)
    print("Inserted Configuration ID: ", config_id)

    """config1 = TestConfig("Temperature Test", sens1, 10, 1.5, 12.0, 80.0, 10.0, 90.0)
    config_id1 = db.add_test_config(config1)
    print("Inserted Configuration ID: ", config_id1)

    configu = db.get_all_test_configs()
    print(configu)"""
except Exception as e:
    print(e)

test_run = TestRun(config)
test_run.execute()

run_id = None
try:
    run_id = db.save_test_run(test_run, config_id)
except Exception as e:
    print("Save failed", e)
try:
    if run_id is not None:
            print(db.get_test_run(run_id))
    else:
        print("test run wasn't saved")



finally:
    db.close()

