from src.testbench.sensor import Sensor
import datetime as dt

class Measurement:
    def __init__(self, sensor : Sensor, value):
        self.sensor = sensor
        self.value = value
        self.unit = self.sensor.unit
        self.timestamp = dt.datetime.now()

    @property
    def sensor(self):
        return self._sensor

    @sensor.setter
    def sensor(self, sensor):
        if isinstance(sensor, Sensor):
            self._sensor = sensor
        else:
            raise TypeError("Sensor is not of Sensor class")

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        if isinstance(value, bool):
            raise TypeError("Boolean is not allowed")
        
        if not isinstance(value, (int, float)):
            raise TypeError("Value is not a numerical value(float or int)")
        
        self._value = value
            