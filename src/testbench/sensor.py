class Sensor:
    def __init__(self, sensor_id, sensor_type, unit, location):
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.unit = unit
        self.location = location

    def get_info(self):
        return f"Sensor ID: {self.sensor_id} | Type: {self.sensor_type} | Unit: {self.unit} | Location: {self.location}"

    @property
    def sensor_id(self):
        return self._sensor_id

    @sensor_id.setter
    def sensor_id(self, sensor_id):
        if sensor_id is None or not isinstance(sensor_id, str) or sensor_id.strip() == "":
            raise ValueError("Sensor ID cannot be None or empty string!!")
        else:
            self._sensor_id = sensor_id.strip()

