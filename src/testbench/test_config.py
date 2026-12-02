from src.testbench.sensor import Sensor

class TestConfig:
    def __init__(self, test_name, sensor, num_readings, interval, lower_limit, upper_limit):
        self.test_name = test_name
        self.sensor = sensor
        self.num_readings = num_readings
        self.interval = interval
        self._lower_limit = None
        self._upper_limit = None
        self.lower_limit = lower_limit
        self.upper_limit = upper_limit
        

    @staticmethod
    def compare_limits(lower, upper):
        if lower >= upper:
            raise ValueError("Lower limit must be less than upper")
            
    @property
    def lower_limit(self):
        return self._lower_limit

    @lower_limit.setter
    def lower_limit(self, l_limit):
        if isinstance(l_limit, bool):
            raise TypeError("Boolean value not allowed")
        if not isinstance(l_limit, (int, float)):
            raise TypeError("Only INT or FLOAT values are allowed")
        if self._lower_limit is not None:
            self.compare_limits(l_limit, self.upper_limit)
            self._lower_limit = l_limit
        else:
            self._lower_limit = l_limit

    @property
    def upper_limit(self):
        return self._upper_limit

    @upper_limit.setter
    def upper_limit(self, u_limit):
        if isinstance(u_limit, bool):
            raise TypeError("Boolean value not allowed")
        if not isinstance(u_limit, (int, float)):
            raise TypeError("Only INT or FLOAT values are allowed")
        if self._lower_limit is not None:
            self.compare_limits(self.lower_limit, u_limit)
            self._upper_limit = u_limit
        else:
            self._upper_limit = u_limit

    @property
    def test_name(self):
        return self._test_name
    
    @test_name.setter
    def test_name(self, test_name):
        if test_name is None or not isinstance(test_name, str) or test_name.strip() == "":
            raise ValueError("Test Name cannot be None or empty string!!")
        else:
            self._test_name = test_name.strip()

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
    def num_readings(self):
        return self._num_readings

    @num_readings.setter
    def num_readings(self, val):
        if isinstance(val, bool):
            raise TypeError("Boolean values are not accepted")
        if not isinstance(val, int):
            raise TypeError("Only INT values are accepted")
        if val <= 0:
            raise ValueError("Number of Readings should be greater than 0")
        self._num_readings = val
        

    @property
    def interval(self):
        return self._interval

    @interval.setter
    def interval(self, val):
        if isinstance(val, bool):
            raise TypeError("Boolean values are not accepted")
        if not isinstance(val, (int, float)):
            raise TypeError("Only INT or FLOAT values are accepted")
        if val <= 0:
            raise ValueError("Interval should be greater than 0")
        self._interval = val

    def get_config_info(self):
        return f"Test: {self.test_name} | Sensor: {self.sensor.sensor_id} | Readings: {self.num_readings} | Interval: {self.interval} seconds"

    