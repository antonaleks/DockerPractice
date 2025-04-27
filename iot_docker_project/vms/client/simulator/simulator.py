import paho.mqtt.client as mqtt
import time
import random
import os
import json
from datetime import datetime

# --- Конфигурация ---
# Читаем из переменных окружения или используем значения по умолчанию
SENSOR_TYPE = os.getenv('SENSOR_TYPE', 'Temperature')
SENSOR_NAME = os.getenv('SENSOR_NAME', 'Sensor_T1')
PUBLISH_INTERVAL_SEC = int(os.getenv('PUBLISH_INTERVAL_SEC', 5))
MQTT_BROKER_HOST = os.getenv('MQTT_BROKER_HOST', 'localhost') # Нужно будет указать IP машины B!
MQTT_BROKER_PORT = int(os.getenv('MQTT_BROKER_PORT', 1883))
# Используем день рождения как модификатор (пример)
BIRTH_DAY_MODIFIER = int(os.getenv('BIRTH_DAY', '20')) # День твоего рождения

# --- Базовый класс Сенсора ---
class Sensor:
    def __init__(self, name):
        self.name = name

    def generate_value(self):
        # Базовый метод, должен быть переопределен наследниками
        raise NotImplementedError("Subclasses must implement generate_value()")

# --- Конкретные типы сенсоров ---
class TemperatureSensor(Sensor):
    def generate_value(self):
        # Симуляция температуры: базовое значение + шум + влияние дня рождения
        base_temp = 20.0
        noise = random.uniform(-1.5, 1.5)
        # Пример использования дня рождения (можно усложнить)
        modifier = BIRTH_DAY_MODIFIER / 10.0
        return round(base_temp + noise + modifier * random.choice([-0.5, 0.5]), 2)

class PressureSensor(Sensor):
    def generate_value(self):
        # Симуляция давления: базовое + шум * модификатор дня рождения
        base_pressure = 1013.0 # гПа
        noise = random.uniform(-5.0, 5.0)
        return round(base_pressure + noise * (BIRTH_DAY_MODIFIER / 10.0), 1)

class HumiditySensor(Sensor):
    def generate_value(self):
        # Симуляция влажности (%): от 30 до 70 + модификатор
        base_humidity = 50.0
        range_modifier = BIRTH_DAY_MODIFIER / 2.0 # Пример влияния ДР на диапазон
        return round(random.uniform(max(0, base_humidity - range_modifier), min(100, base_humidity + range_modifier)), 1)

class VoltageSensor(Sensor):
    def generate_value(self):
        # Симуляция напряжения (В): 220В + шум + всплеск/падение с вероятностью, зависящей от ДР
        base_voltage = 220.0
        noise = random.uniform(-2.0, 2.0)
        spike_prob = BIRTH_DAY_MODIFIER / 1000.0 # Вероятность всплеска/падения
        spike = 0
        if random.random() < spike_prob:
            spike = random.uniform(-15.0, 15.0)
        return round(base_voltage + noise + spike, 2)

# --- Словарь для создания сенсоров по типу ---
SENSOR_CLASSES = {
    'Temperature': TemperatureSensor,
    'Pressure': PressureSensor,
    'Humidity': HumiditySensor,
    'Voltage': VoltageSensor,
}

# --- Логика MQTT клиента ---
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[{SENSOR_NAME}] Connected to MQTT Broker!")
    else:
        print(f"[{SENSOR_NAME}] Failed to connect, return code {rc}")

def on_disconnect(client, userdata, rc):
    print(f"[{SENSOR_NAME}] Disconnected from MQTT Broker.")

def run_sensor():
    # Создаем экземпляр нужного сенсора
    sensor_class = SENSOR_CLASSES.get(SENSOR_TYPE)
    if not sensor_class:
        print(f"Error: Unknown sensor type '{SENSOR_TYPE}'")
        return
    sensor = sensor_class(SENSOR_NAME)

    # Создаем MQTT клиент
    client_id = f'sensor-{SENSOR_TYPE}-{SENSOR_NAME}-{random.randint(0, 1000)}'
    client = mqtt.Client(client_id=client_id)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect

    # Подключаемся к брокеру
    try:
        print(f"[{SENSOR_NAME}] Connecting to {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}...")
        client.connect(MQTT_BROKER_HOST, MQTT_BROKER_PORT, 60)
    except Exception as e:
        print(f"[{SENSOR_NAME}] Error connecting to MQTT Broker: {e}")
        return

    # Запускаем цикл обработки сообщений MQTT в отдельном потоке
    client.loop_start()

    # Основной цикл публикации данных
    try:
        while True:
            value = sensor.generate_value()
            timestamp = datetime.utcnow().isoformat() + "Z" # Формат времени ISO 8601 UTC

            # Формируем топик и сообщение (в формате JSON)
            topic = f"/sensor/{SENSOR_TYPE.lower()}"
            payload = json.dumps({
                "name": SENSOR_NAME,
                "value": value,
                "type": SENSOR_TYPE,
                "timestamp": timestamp # Добавляем временную метку
            })

            # Публикуем сообщение
            result = client.publish(topic, payload)
            # Проверяем статус публикации
            status = result.rc
            if status == mqtt.MQTT_ERR_SUCCESS:
                print(f"[{SENSOR_NAME}] Sent `{payload}` to topic `{topic}`")
            else:
                print(f"[{SENSOR_NAME}] Failed to send message to topic {topic}. Error code: {status}")

            # Ждем перед следующей публикацией
            time.sleep(PUBLISH_INTERVAL_SEC)

    except KeyboardInterrupt:
        print(f"[{SENSOR_NAME}] Simulation stopped.")
    finally:
        # Останавливаем цикл MQTT и отключаемся
        client.loop_stop()
        client.disconnect()
        print(f"[{SENSOR_NAME}] Cleaned up and disconnected.")

if __name__ == '__main__':
    print(f"--- Starting Sensor Simulator ---")
    print(f"Type: {SENSOR_TYPE}")
    print(f"Name: {SENSOR_NAME}")
    print(f"Interval: {PUBLISH_INTERVAL_SEC}s")
    print(f"Broker: {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}")
    print(f"Birth Day Modifier: {BIRTH_DAY_MODIFIER}")
    print(f"-------------------------------")
    run_sensor()
