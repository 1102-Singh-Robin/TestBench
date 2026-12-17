from pathlib import Path
from src.testbench.measurement import Measurement
import csv

class CSVExporter:
    def __init__(self, file_path):
        self.file_path = file_path

    @property
    def file_path(self):
        return self._file_path

    @file_path.setter
    def file_path(self, file_path):
        if not isinstance(file_path, (str, Path)):
            raise ValueError("Invalid File Path, not of csv file")
        
        if isinstance(file_path, str):
            if not file_path.strip():
                raise ValueError("File path cannot be empty string!!")
            file_path = file_path.strip()

        file_path = Path(file_path)

        if file_path.suffix.lower() != ".csv":
            raise ValueError("File path should be to csv file")
        self._file_path = file_path

    def export_measurements(self, measurements:Measurement):
        if isinstance(measurements, list):
            for mes in measurements:
                if not isinstance(mes, Measurement):
                    raise TypeError("List must only contain Measurements")
            with open(self.file_path, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Sensor ID" ,"Sensor Type", "Value", "Unit","Timestamp"])
                for mes in measurements:
                    writer.writerow([mes.sensor.sensor_id, mes.sensor.sensor_type, mes.value, mes.unit, mes.timestamp.isoformat(timespec="seconds")])
            
        else:
            raise TypeError("Measurements should be a list")
        