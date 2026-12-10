from src.testbench.sensor import Sensor
__test__ = False
class TestConfig:
    __test__ = False
    def __init__(self, test_name, sensor, num_readings, interval, lower_limit, upper_limit, safety_lower_limit, safety_upper_limit):
        self.test_name = test_name
        self.sensor = sensor
        self.num_readings = num_readings
        self.interval = interval
        
        self._lower_limit = None
        self._upper_limit = None
        self._safety_lower_limit = None
        self._safety_upper_limit = None

        self.lower_limit = lower_limit
        self.upper_limit = upper_limit
        self.safety_lower_limit = safety_lower_limit
        self.safety_upper_limit = safety_upper_limit

    
    #=====================static methods=================================
    @staticmethod
    def validate_number(value):
        if isinstance(value, bool):
            raise TypeError("Boolean value not allowed")
        if not isinstance(value, (int, float)):
            raise TypeError("Only INT or FLOAT values are allowed")
        
    
    #====================================================================
    #helper function
    def validate_safety_limits(self, limit_type, value):
        up = self.upper_limit
        low = self.lower_limit
        s_up = self.safety_upper_limit
        s_low = self.safety_lower_limit
        
        match limit_type:
            case "upper":
                up = value
            case "lower":
                low = value
            case "safety_upper":
                s_up = value
            case "safety_lower":
                s_low = value
        if low is not None and up is not None:              
            if low >= up:
                raise ValueError("Lower limit should be less than upper limit")

        if s_low is not None and low is not None:
            if s_low > low:
                raise ValueError("Lower Limit should within safety lower limit")

        if s_up is not None and up is not None:
            if s_up < up:
                raise ValueError("Upper limit should be within Safety upper limit")   

        if s_up is not None and s_low is not None:
            if s_up <= s_low:
                raise ValueError("Safety upper needs to be greater than Safety low")             
    
    @property
    def safety_lower_limit(self):
        return self._safety_lower_limit

    @safety_lower_limit.setter
    def safety_lower_limit(self, sf_l_limit):
        self.validate_number(sf_l_limit)
        self.validate_safety_limits("safety_lower", sf_l_limit)
        self._safety_lower_limit = sf_l_limit

    @property
    def safety_upper_limit(self):
        return self._safety_upper_limit

    @safety_upper_limit.setter
    def safety_upper_limit(self, sf_u_limit):
        self.validate_number(sf_u_limit)
        self.validate_safety_limits("safety_upper", sf_u_limit)
        self._safety_upper_limit = sf_u_limit
            
    @property
    def lower_limit(self):
        return self._lower_limit

    @lower_limit.setter
    def lower_limit(self, l_limit):
        self.validate_number(l_limit)
        self.validate_safety_limits("lower", l_limit)
        self._lower_limit = l_limit

    @property
    def upper_limit(self):
        return self._upper_limit

    @upper_limit.setter
    def upper_limit(self, u_limit):
        self.validate_number(u_limit)
        self.validate_safety_limits("upper", u_limit)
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
            raise TypeError("Boolean value not allowed")
        if not isinstance(val, int):
            raise TypeError("Only INT values are allowed")
        if val <= 0:
            raise ValueError("Number of Readings should be greater than 0")
        self._num_readings = val
        

    @property
    def interval(self):
        return self._interval

    @interval.setter
    def interval(self, val):
        self.validate_number(val)
        if val <= 0:
            raise ValueError("Interval should be greater than 0")
        self._interval = val

    def get_config_info(self):
        return f"Test: {self.test_name} | Sensor: {self.sensor.sensor_id} | Readings: {self.num_readings} | Interval: {self.interval} seconds"

    