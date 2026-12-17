import sqlite3
from pathlib import Path
from src.testbench.sensor import Sensor
from src.testbench.config import TestConfig
from src.testbench.run import TestRun
from src.testbench.measurement import Measurement

class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.connection = None

    def connect(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self.connection.execute("PRAGMA foreign_keys = ON")

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def create_tables(self):
        sql_file = Path("sql/create_tables.sql")

        with open(sql_file, "r") as file:
            sql_script = file.read()

        self.connection.executescript(sql_script)
        self.connection.commit()
        print("Tables created successfully")

    def get_tables(self):
        sql = """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        """
        return self.connection.execute(sql).fetchall()

    # ===================================Sensor=========================================
    def add_sensor(self, sensor: Sensor):
        sql = """
        INSERT INTO sensors(sensor_id, sensor_type, unit, location) VALUES(?,?,?,?)
        """

        if self.sensor_exists(sensor.sensor_id):
            raise ValueError(f"Sensor {sensor.sensor_id} already exists.")
        else:
            sensor_values = (
                sensor.sensor_id,
                sensor.sensor_type,
                sensor.unit,
                sensor.location,
            )

            self.connection.execute(sql, sensor_values)
            self.connection.commit()
        return sensor.sensor_id

    def get_sensor(self, sensor_id):
        sql = """
        SELECT sensor_id, sensor_type, unit, location
        FROM sensors
        WHERE sensor_id = ?
        """

        result = self.connection.execute(sql, (sensor_id,))
        return result.fetchone()

    def get_all_sensors(self):
        sql = """
        SELECT sensor_id, sensor_type, unit, location
        FROM sensors
        ORDER BY sensor_id
        """

        result = self.connection.execute(sql)
        return result.fetchall()

    def sensor_exists(self, sensor_id):
        return bool(self.get_sensor(sensor_id))

    # =================================Test Configs=====================================
    def add_test_config(self, config: TestConfig):
        sql = """INSERT INTO test_configs(test_name, sensor_id, num_readings, readings_interval, lower_limit, upper_limit, safety_lower_limit, safety_upper_limit)
                VALUES(?,?,?,?,?,?,?,?)"""

        conf = (
            config.test_name,
            config.sensor.sensor_id,
            config.num_readings,
            config.interval,
            config.lower_limit,
            config.upper_limit,
            config.safety_lower_limit,
            config.safety_upper_limit,
        )

        cursor = self.connection.execute(sql, conf)
        self.connection.commit()
        return cursor.lastrowid

    def get_test_config(self, config_id):
        sql = """
        SELECT *
        FROM test_configs
        WHERE config_id = ?
        """

        result = self.connection.execute(sql, (config_id,))
        return result.fetchone()

    def get_all_test_configs(self):
        sql = """
            SELECT *
            FROM test_configs
            """

        result = self.connection.execute(sql)
        return result.fetchall()

    def get_or_create_test_config(self, config: TestConfig):
        sql = """
        SELECT config_id
        FROM test_configs
        WHERE (test_name, sensor_id, num_readings, readings_interval, lower_limit, upper_limit, safety_lower_limit, safety_upper_limit) = (?,?,?,?,?,?,?,?)
        """

        conf = (
            config.test_name,
            config.sensor.sensor_id,
            config.num_readings,
            config.interval,
            config.lower_limit,
            config.upper_limit,
            config.safety_lower_limit,
            config.safety_upper_limit,
        )

        result = self.connection.execute(sql, conf)
        row = result.fetchone()
        if row is not None:
            return row[0]
        else:
            return self.add_test_config(config)

    # ===================================Test Runs======================================
    def get_test_run(self, run_id):
        sql = """
        SELECT *
        FROM test_runs
        WHERE run_id = ?
        """

        result = self.connection.execute(sql, (run_id,))
        return result.fetchone()

    def get_all_test_runs(self):
        sql = """
        SELECT *
        FROM test_runs
        ORDER BY run_id ASC
        """

        result = self.connection.execute(sql)
        return result.fetchall()
    
    def save_test_run(self, test_run: TestRun, config_id: int):
        try:
            sql = """INSERT INTO test_runs(config_id, status, start_time, end_time, overall_result) VALUES(?,?,?,?,?)"""

            run = (
                config_id,
                test_run.status,
                test_run.start_time.isoformat(timespec="seconds") if test_run.start_time else None,
                test_run.end_time.isoformat(timespec="seconds") if test_run.end_time else None,
                test_run.overall_result,
            )

            cursor = self.connection.execute(sql, run)
            run_id = cursor.lastrowid

            sql = """INSERT INTO measurements(run_id, value, unit, timestamp) VALUES(?,?,?,?)"""
            for measurement in test_run.measurements:
                meas_val = (
                    run_id,
                    measurement.value,
                    measurement.unit,
                    measurement.timestamp.isoformat(timespec="seconds"),
                )
                self.connection.execute(sql, meas_val)
            self.connection.commit()
            return run_id

        except Exception as e:
            self.connection.rollback()
            print("Transaction failed, changes reverted", e)
            raise

    # ===================================Measurements===================================
    def add_measurement(self, run_id: int, measurement: Measurement):
        sql = """INSERT INTO measurements(run_id, value, unit, timestamp) VALUES(?,?,?,?)"""
        meas_val = (
            run_id,
            measurement.value,
            measurement.unit,
            measurement.timestamp.isoformat(timespec="seconds"),
        )
        cursor = self.connection.execute(sql, meas_val)
        self.connection.commit()
        return cursor.lastrowid

    def get_measurement(self, measurement_id):
        sql = """
        SELECT *
        FROM measurements
        WHERE measurement_id = ?
        """

        result = self.connection.execute(sql, (measurement_id,))
        return result.fetchone()

    def get_all_measurements(self):
        sql = """
            SELECT *
            FROM measurements
            """

        result = self.connection.execute(sql)
        return result.fetchall()

    def get_measurements_by_run_id(self, run_id):
        sql = """
            SELECT *
            FROM measurements
            WHERE run_id = ?
            ORDER BY measurement_id ASC
            """ 

        result = self.connection.execute(sql, (run_id,))
        return result.fetchall()

    def get_measurements_with_sensor_by_run_id(self, run_id):
        sql = """
            SELECT
                measurements.measurement_id,
                measurements.value,
                measurements.timestamp,
                sensors.sensor_id,
                sensors.sensor_type,
                sensors.unit AS sensor_unit,
                sensors.location
            FROM measurements
            JOIN test_runs
                ON measurements.run_id = test_runs.run_id
            JOIN test_configs
                ON test_runs.config_id = test_configs.config_id
            JOIN sensors
                ON test_configs.sensor_id = sensors.sensor_id
            WHERE test_runs.run_id = ?
            ORDER BY measurements.measurement_id ASC
            """

        result = self.connection.execute(sql, (run_id,))
        return result.fetchall()
