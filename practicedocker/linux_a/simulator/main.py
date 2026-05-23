import json
import os
import time

import paho.mqtt.client as mqtt

from sensor import SENSOR_TYPES

BROKER_HOST = os.getenv("SIM_HOST", "mosquitto")
BROKER_PORT = int(os.getenv("SIM_PORT", "1883"))
CLIENT_NAME = os.getenv("SIM_NAME", "sensor_1")
SIM_PERIOD = float(os.getenv("SIM_PERIOD", "2.0"))
SIM_TYPE = os.getenv("SIM_TYPE", "temperature")

sensor_class = SENSOR_TYPES.get(SIM_TYPE, SENSOR_TYPES["temperature"])
sensor = sensor_class(CLIENT_NAME)
topic = f"sensors/{sensor.type}/{CLIENT_NAME}"


def on_publish(client, userdata, mid):
    print(f"[{CLIENT_NAME}] published mid={mid} -> {topic}", flush=True)


def connect_with_retry(client, host, port, retries=15, delay=3):
    for attempt in range(1, retries + 1):
        try:
            client.connect(host, port, keepalive=60)
            print(f"[{CLIENT_NAME}] Connected to {host}:{port}", flush=True)
            return
        except Exception as exc:
            print(f"[{CLIENT_NAME}] Attempt {attempt}/{retries} failed: {exc}. Retry in {delay}s...", flush=True)
            time.sleep(delay)
    raise RuntimeError(f"Could not connect to {host}:{port} after {retries} attempts")


client = mqtt.Client(client_id=CLIENT_NAME)
client.on_publish = on_publish

connect_with_retry(client, BROKER_HOST, BROKER_PORT)
client.loop_start()

print(f"[{CLIENT_NAME}] Sensor type={SIM_TYPE}, topic={topic}, period={SIM_PERIOD}s", flush=True)

while True:
    data = sensor.read()
    payload = json.dumps(data)
    client.publish(topic, payload, qos=1)
    print(f"[{CLIENT_NAME}] {payload}", flush=True)
    time.sleep(SIM_PERIOD)
