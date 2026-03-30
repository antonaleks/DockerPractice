import json 
import os 
import time
import paho.mqtt.client as mqtt
from datetime import datetime

from vms.client.simulator.sensors import SENSOR_CLASSES

#MQTT
MQTT_HOST = os.getenv("MQTT_HOST")
MQTT_PORT = int(os.getenv("MQTT_PORT"))

SENSOR_NAME = os.getenv("SENSOR_NAME")
SENSOR_TYPE = os.getenv("SENSOR_TYPE")
FORMULA_TYPE = os.getenv("FORMULA_TYPE")
TOPIC_MODE = os.getenv("TOPIC_MODE")
PUBLISH_INTERVAL = int(os.getenv("PUBLISH_INTERVAL"))

BIRTHDAY_DAY = int(os.getenv("BIRTHDAY_DAY"))
BIRTHDAY_MONTH = int(os.getenv("BIRTHDAY_MONTH"))
BIRTHDAY_YEAR = int(os.getenv("BIRTHDAY_YEAR"))

sensor_class = SENSOR_CLASSES.get(SENSOR_TYPE)

# Проверяем, что класс сенсора существует
if sensor_class is None:
    raise ValueError(f"Такого сенсора не существует: {SENSOR_TYPE}")

sensor = sensor_class(name = SENSOR_NAME, 
                      sensor_type=SENSOR_TYPE,
                      formula_type=FORMULA_TYPE,
                      birthday_day=BIRTHDAY_DAY,
                      birthday_month=BIRTHDAY_MONTH,
                      birth_year=BIRTHDAY_YEAR)

client = mqtt.Client(client_id=SENSOR_NAME)
client.connect(MQTT_HOST, MQTT_PORT, 60)

print(f"Подключен к брокеру MQTT по {MQTT_HOST}, {MQTT_PORT}")

# Бесконечный цикл отправки
while True: 

    #Генерируем новое число
    value = sensor.generate_value()
    
    if TOPIC_MODE == "json":
        topic = f"sensors/{sensor.sensor_type}"

        payload = {
            "name": sensor.name,
            "sensor_type": sensor.sensor_type,
            "value": value,
            "unit": sensor.unit_of_measurement,
        }
        client.publish(topic, json.dumps(payload))

    elif TOPIC_MODE == "value":
        topic = f"sensors/{sensor.sensor_type}/{sensor.name}/value"
        client.publish(topic, value)

    else:
        raise ValueError(f"Неправильный режим: {TOPIC_MODE}")
    
    print(f"{value} в {topic}")
    time.sleep(PUBLISH_INTERVAL)