import paho.mqtt.client as mqtt
import time
import random
import os
import json

# Базовый класс Sensor
class Sensor:
    def __init__(self, sensor_name, sensor_type, birth_date_operand):
        self.sensor_name = sensor_name
        self.sensor_type = sensor_type
        self.birth_date_operand = birth_date_operand
        self.current_value = self._initialize_value()

    def _initialize_value(self):
        if self.sensor_type == "temperature":
            return random.uniform(15.0, 25.0)
        elif self.sensor_type == "pressure":
            return random.uniform(980.0, 1050.0)
        elif self.sensor_type == "current":
            return random.uniform(0.5, 5.0)
        elif self.sensor_type == "humidity":
            return random.uniform(30.0, 70.0)
        else:
            return random.uniform(0, 100)

    def generate_new_value(self):
        change = random.uniform(-0.5, 0.5)
        modifier_from_birth = 1.0
        if self.birth_date_operand != 0:
             modifier_from_birth = self.birth_date_operand / 10.0 if self.birth_date_operand >=1 else 1.0

        if self.sensor_type == "temperature":
            self.current_value += change * modifier_from_birth
            self.current_value = max(0, min(50, self.current_value))
        elif self.sensor_type == "pressure":
            self.current_value += change * 5 * modifier_from_birth
            self.current_value = max(900, min(1100, self.current_value))
        elif self.sensor_type == "current":
            self.current_value += change * 0.1 * modifier_from_birth
            self.current_value = max(0, min(10, self.current_value))
        elif self.sensor_type == "humidity":
            self.current_value += change * 2 * modifier_from_birth
            self.current_value = max(0, min(100, self.current_value))
        else:
            self.current_value += change
        return round(self.current_value, 2)

    def get_topic_and_payload_type(self, topic_style="json"):
        value = self.generate_new_value()

        topic_for_default_style = f"sensors/{self.sensor_type}"
        payload = json.dumps({"name": self.sensor_name, "value": value})

        if topic_style == "value_in_topic":
            topic_for_value_style = f"sensors/{self.sensor_type}/{self.sensor_name}/value"
            payload_for_value_style = str(value)
            return topic_for_value_style, payload_for_value_style

        return topic_for_default_style, payload


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"INFO [{client._client_id.decode() if client._client_id else 'UnknownSensor'}]: Connected to MQTT Broker!")
    else:
        print(f"ERROR [{client._client_id.decode() if client._client_id else 'UnknownSensor'}]: Failed to connect to MQTT Broker, return code {rc}")

def on_publish(client, userdata, mid):
    pass

if __name__ == "__main__":
    MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "localhost")
    MQTT_BROKER_PORT_STR = os.getenv("MQTT_BROKER_PORT", "1883")
    try:
        MQTT_BROKER_PORT = int(MQTT_BROKER_PORT_STR)
    except ValueError:
        print(f"FATAL ERROR (Initial Env Parse): Invalid MQTT_BROKER_PORT: '{MQTT_BROKER_PORT_STR}'. Must be an integer.")
        exit(1)

    SENSOR_NAME = os.getenv("SENSOR_NAME", "default_sensor")
    SENSOR_TYPE = os.getenv("SENSOR_TYPE", "temperature")
    PUBLISH_INTERVAL_STR = os.getenv("PUBLISH_INTERVAL", "5")
    try:
        PUBLISH_INTERVAL = int(PUBLISH_INTERVAL_STR)
        if PUBLISH_INTERVAL <= 0:
            print(f"WARN [{SENSOR_NAME}]: PUBLISH_INTERVAL ('{PUBLISH_INTERVAL_STR}') is not positive, defaulting to 5 seconds.")
            PUBLISH_INTERVAL = 5
    except ValueError:
        print(f"FATAL ERROR [{SENSOR_NAME}]: Invalid PUBLISH_INTERVAL: '{PUBLISH_INTERVAL_STR}'. Must be an integer.")
        exit(1)

    BIRTH_DAY_STR = os.getenv("BIRTH_DAY_OPERAND", "13")
    try:
        BIRTH_DAY = int(BIRTH_DAY_STR)
    except ValueError:
        print(f"FATAL ERROR [{SENSOR_NAME}]: Invalid BIRTH_DAY_OPERAND: '{BIRTH_DAY_STR}'. Must be an integer.")
        exit(1)

    TOPIC_STYLE = os.getenv("TOPIC_STYLE", "json")

    print(f"\n--- Sensor Simulator Starting: {SENSOR_NAME} ({SENSOR_TYPE}) ---")
    print(f"Target MQTT Broker: {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}")
    print(f"Publish Interval: {PUBLISH_INTERVAL}s, Topic Style: {TOPIC_STYLE}")
    print(f"-----------------------------------------------------\n")

    client_id = f"sensor-{SENSOR_NAME}-{random.randint(0,10000)}"
    client = mqtt.Client(client_id=client_id, callback_api_version=mqtt.CallbackAPIVersion.VERSION1)
    client.user_data_set(SENSOR_NAME)
    client.on_connect = on_connect
    client.on_publish = on_publish

    try:
        client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
    except Exception as e:
        print(f"FATAL ERROR [{SENSOR_NAME}]: Could not connect to MQTT Broker: {e}")
        exit(1)

    client.loop_start()
    sensor = Sensor(SENSOR_NAME, SENSOR_TYPE, BIRTH_DAY)

    try:
        while True:
            topic, payload = sensor.get_topic_and_payload_type(TOPIC_STYLE)
            result = client.publish(topic, payload)
            status = result[0]
            if status == 0:
                print(f"INFO [{SENSOR_NAME}]: Sent `{payload}` to topic `{topic}`")
            else:
                print(f"ERROR [{SENSOR_NAME}]: Failed to send message to topic {topic}, status: {status}")

            time.sleep(PUBLISH_INTERVAL)
    except KeyboardInterrupt:
        print(f"INFO [{SENSOR_NAME}]: Simulation stopped by user (KeyboardInterrupt).")
    except Exception as e:
        print(f"FATAL ERROR [{SENSOR_NAME}]: An error occurred in the main loop: {e}")
    finally:
        print(f"INFO [{SENSOR_NAME}]: Stopping and disconnecting...")
        client.loop_stop()
        client.disconnect()