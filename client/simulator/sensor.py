import paho.mqtt.client as mqtt
import time, os, random, math

class Sensor:
    def __init__(self):
        self.host = os.environ.get('SIM_HOST', 'localhost')
        self.port = int(os.environ.get('SIM_PORT', 1883))
        self.name = os.environ.get('SIM_NAME', 'sensor')
        self.sensor_type = os.environ.get('SIM_TYPE', 'temperature')
        self.interval = float(os.environ.get('SIM_INTERVAL', 2))
        self.topic_format = os.environ.get('SIM_TOPIC_FORMAT', 'raw')
        self.client = mqtt.Client()

    def generate(self):
        return round(random.uniform(20, 30), 2)

    def publish(self):
        self.client.connect(self.host, self.port)
        topic = f"sensors/{self.sensor_type}/{self.name}"
        while True:
            value = self.generate()
            if self.topic_format == 'json':
                payload = f'{{"name":"{self.name}","value":{value}}}'
            else:
                payload = str(value)
            self.client.publish(topic, payload)
            print(f"[{self.sensor_type}] {topic}: {payload}")
            time.sleep(self.interval)

class TemperatureSensor(Sensor):
    def generate(self):
        return round(20 + 10 * math.sin(time.time() / 10), 2)

class PressureSensor(Sensor):
    def generate(self):
        return round(random.uniform(950, 1050), 2)

class CurrentSensor(Sensor):
    def generate(self):
        return round(random.uniform(0.1, 5.0), 2)

class HumiditySensor(Sensor):
    def generate(self):
        return round(random.uniform(30, 90), 2)

TYPES = {
    'temperature': TemperatureSensor,
    'pressure': PressureSensor,
    'current': CurrentSensor,
    'humidity': HumiditySensor,
}

if __name__ == '__main__':
    sensor_type = os.environ.get('SIM_TYPE', 'temperature')
    sensor = TYPES.get(sensor_type, TemperatureSensor)()
    sensor.publish()