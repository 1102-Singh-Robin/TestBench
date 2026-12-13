from src.testbench.config import TestConfig
from src.testbench.measurement import Measurement
import random as rd
import datetime as dt
import time
import numpy as np
class TestRun:
    __test__ = False
    def __init__(self, config):
        self.config = config
        self.status = "NOT_STARTED"
        self.start_time = None
        self.end_time = None
        self.measurements = []
        self.overall_result = None

    @property
    def config(self):
        return self._config

    @config.setter
    def config(self, config):
        if isinstance(config, TestConfig):
            self._config = config
        else:
            raise TypeError("Object is not an instance of TestConfig class")

    def generate_reading(self):
        reading = rd.uniform(self.config.lower_limit, self.config.upper_limit)
        mt = Measurement(self.config.sensor, reading)
        self.measurements.append(mt)
        return mt

    def execute(self):
        if self.status == "NOT_STARTED":
            self.status = "RUNNING"
            self.start_time = dt.datetime.now()
            for i in range(self.config.num_readings):
                measurement = self.generate_reading()
                if not self.is_safe(measurement):
                    self.status = "ABORTED"
                    break
                if i < (self.config.num_readings - 1):
                    time.sleep(self.config.interval)

            self.overall_evaluation()
            self.end_time = dt.datetime.now()
            if self.status != "ABORTED":
                self.status = "COMPLETED"

            print(f"Status: {self.status} | Overall Result: {self.overall_result}")

        else:
            if self.status == "COMPLETED":
                raise ValueError("Test has been executed already")
            elif self.status == "RUNNING":
                raise ValueError("Test is running!!")
            elif self.status == "ABORTED":
                raise ValueError("Test got aborted!!")

    def evaluate(self, measurement):
        if (
            measurement.value >= self.config.lower_limit
            and measurement.value <= self.config.upper_limit
        ):
            return True
        else:
            return False

    def overall_evaluation(self):
        self.overall_result = True
        for m in self.measurements:
            if not self.evaluate(m):
                self.overall_result = False

    def is_safe(self, measurement: Measurement):
        if (
            measurement.value >= self.config.safety_lower_limit
            and measurement.value <= self.config.safety_upper_limit
        ):
            return True
        return False

    def get_measurements_analysis(self):
        readings = np.array([mes.value for mes in self.measurements])

        if readings.size == 0:
            raise ValueError("Measurements list is empty in TestRun")
        
        return {
            "Minimum": readings.min(),
            "Maximum": readings.max(),
            "Mean": readings.mean(),
            "Median": np.median(readings),
            "Variance": readings.var(ddof=0),
            "Standard Deviation": readings.std(ddof=0)
            }


