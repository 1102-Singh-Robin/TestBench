from src.testbench.databasemanager import DatabaseManager
from src.testbench.csv_exporter import CSVExporter
from src.testbench.sensor import Sensor
from src.testbench.measurement import Measurement
import datetime as dt

class Application:
    def __init__(self, database_manager, csv_exporter):
        self.database_manager = database_manager
        self.csv_exporter = csv_exporter

    @property
    def database_manager(self):
        return self._database_manager

    @database_manager.setter
    def database_manager(self, database_manager):
        if not isinstance(database_manager, DatabaseManager):
            raise TypeError("Input is not an object of Database Manager class")
        self._database_manager = database_manager

    @property
    def csv_exporter(self):
        return self._csv_exporter

    @csv_exporter.setter
    def csv_exporter(self, csv_exporter):
        if not isinstance(csv_exporter, CSVExporter):
            raise TypeError("Input is not an object of CSV Exporter class")
        self._csv_exporter = csv_exporter

    def get_run_measurements(self, run_id):
        if not self.database_manager.get_test_run(run_id):
            raise ValueError("Run id does not exist in the database.")

        records = self.database_manager.get_measurements_with_sensor_by_run_id(run_id)
        measurements = []

        if records:
            sens = Sensor(records[0]["sensor_id"],
                        records[0]["sensor_type"], 
                        records[0]["sensor_unit"], 
                        records[0]["location"])

            for row in records:
                mes = Measurement(sens, 
                                  row["value"], 
                                  dt.datetime.fromisoformat(row["timestamp"]))
                measurements.append(mes)
        return measurements

    def export_run_to_csv(self, run_id):
        measurements = self.get_run_measurements(run_id)
        self.csv_exporter.export_measurements(measurements)