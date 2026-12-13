from src.testbench.sensor import Sensor
from src.testbench.measurement import Measurement
import numpy as np

class TestBench:
    __test__ = False
    def __init__(self, bench_name):
        self.bench_name = bench_name
        self.sensors = []
        self.measurements = []

    def add_sensor(self, sensor):
        if isinstance(sensor, Sensor):
            
            if any(sensor.sensor_id == sens.sensor_id for sens in self.sensors):
                raise ValueError(f"Sensor is already in the list with sensor_id: {sensor.sensor_id}")
            else:
                self.sensors.append(sensor)
        else:
            raise TypeError("Object is not an instance of Sensor class")
        
    def get_sensors(self):
        return self.sensors

    def add_measurement(self, measurement):
        if isinstance(measurement, Measurement):
            if measurement.sensor in self.sensors:
                self.measurements.append(measurement)
            else:
                raise ValueError("Sensor is not associated with this TestBench")
        else:
            raise TypeError("Value is not an instance of Measurement class")

    def get_measurements(self):
        return self.measurements

    def get_measurements_by_sensor(self, sensor):
        if isinstance(sensor, Sensor):
            if sensor not in self.sensors:
                raise ValueError("Sensor is not associated with this bench.")
            else:
                return list(filter(lambda x: x.sensor == sensor, self.measurements))
        else:
            raise TypeError("Object is not an instance of Sensor class")

    def get_measurements_sorted(self):
        return sorted(self.measurements, key=lambda m: m.timestamp)

    def get_measurements_statistics(self, sensor):
            sensor_measurements = self.get_measurements_by_sensor(sensor)

            if len(sensor_measurements) > 0:
                return {
                    "Minimum" : min(m.value for m in sensor_measurements),
                    "Maximum" : max(m.value for m in sensor_measurements),
                    "Average" : round(sum(m.value for m in sensor_measurements) / len(sensor_measurements), 3)}
            else:
                raise ValueError("Sensor has no measurements")

    def get_sensor_summary(self, sensor: Sensor):
        stats = self.get_measurements_statistics(sensor)
        sensor_measurements = self.get_measurements_by_sensor(sensor)
        return {
            "Sensor ID" : sensor.sensor_id,
            "Sensor Type" : sensor.sensor_type,
            "Unit" : sensor.unit,
            "Measurement Count" : len(sensor_measurements),
            "Minimum" : stats["Minimum"],
            "Maximum" : stats["Maximum"],
            "Average" : stats["Average"],
            "First Reading" : min(m.timestamp for m in sensor_measurements),
            "Last Reading" : max(m.timestamp for m in sensor_measurements)
        }

    def get_sensor_measurements_analysis(self, sensor: Sensor):
        mes_by_sensor = self.get_measurements_by_sensor(sensor)
        readings = np.array([mes.value for mes in mes_by_sensor])

        if readings.size == 0:
            raise ValueError("No measurements found for this sensor")
        
        return {
            "Minimum": readings.min(),
            "Maximum": readings.max(),
            "Mean": readings.mean(),
            "Median": np.median(readings),
            "Variance": readings.var(ddof=0),
            "Standard Deviation": readings.std(ddof=0)
            }