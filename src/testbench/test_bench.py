from sensor import Sensor
class TestBench:
    def __init__(self, bench_name):
        self.bench_name = bench_name
        self.sensors = []

    def add_sensor(self, sensor):
        if isinstance(sensor, Sensor):
            if sensor not in self.sensors:
                self.sensors.append(sensor)
            else:
                raise ValueError("Sensor is already in the list.")
        else:
            raise TypeError("Object is not an instance of Sensor class")
        

    def get_sensors(self):
        return self.sensors
    