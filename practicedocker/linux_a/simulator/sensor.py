import random
import time
from abc import ABC, abstractmethod


class Sensor(ABC):
    unit: str = ""

    def __init__(self, name: str):
        self.name = name
        self.type = self.__class__.__name__.replace("Sensor", "").lower()

    @abstractmethod
    def generate(self) -> float:
        pass

    def read(self) -> dict:
        return {
            "sensor_id": self.name,
            "type": self.type,
            "value": round(self.generate(), 2),
            "unit": self.unit,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }


class TemperatureSensor(Sensor):
    unit = "C"

    def __init__(self, name: str):
        super().__init__(name)
        self._value = 20.0

    def generate(self) -> float:
        self._value += random.uniform(-0.5, 0.5)
        return max(-10.0, min(50.0, self._value))


class PressureSensor(Sensor):
    unit = "hPa"

    def __init__(self, name: str):
        super().__init__(name)
        self._value = 1013.25

    def generate(self) -> float:
        self._value += random.uniform(-1.0, 1.0)
        return max(950.0, min(1080.0, self._value))


class CurrentSensor(Sensor):
    unit = "A"

    def __init__(self, name: str):
        super().__init__(name)
        self._value = 5.0

    def generate(self) -> float:
        self._value += random.uniform(-0.2, 0.2)
        return max(0.0, min(20.0, self._value))


class HumiditySensor(Sensor):
    unit = "%"

    def __init__(self, name: str):
        super().__init__(name)
        self._value = 50.0

    def generate(self) -> float:
        self._value += random.uniform(-1.0, 1.0)
        return max(0.0, min(100.0, self._value))


SENSOR_TYPES = {
    "temperature": TemperatureSensor,
    "pressure": PressureSensor,
    "current": CurrentSensor,
    "humidity": HumiditySensor,
}
