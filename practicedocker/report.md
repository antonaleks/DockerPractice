# Отчёт по практической работе «Docker»

**Студент:** Кулаков Родион Андреевич  
**Дата выполнения:** 23.05.2026  
**Docker Hub:** [rodjonn/kulakov-sensor-simulator](https://hub.docker.com/r/rodjonn/kulakov-sensor-simulator)

---

## 1. Задание

Развернуть IoT-систему сбора и визуализации данных с датчиков на базе Docker. Система состоит из трёх логических машин:

- **Linux A** — 6 контейнеров-симуляторов датчиков, публикуют данные по протоколу MQTT
- **Linux B** — MQTT-брокер Mosquitto, принимает и раздаёт сообщения
- **Linux C** — стек InfluxDB + Telegraf + Grafana: сбор, хранение и визуализация данных

---

## 2. Архитектура системы

```
[Linux A — симуляторы датчиков]
  sensor_temp_1      (temperature, каждые 2с)
  sensor_temp_2      (temperature, каждые 3с)
  sensor_pressure_1  (pressure,    каждые 5с)
  sensor_current_1   (current,     каждые 2с)
  sensor_humidity_1  (humidity,    каждые 4с)
  sensor_humidity_2  (humidity,    каждые 6с)
          │
          │  MQTT (порт 1883)
          ▼
[Linux B — Mosquitto broker]
  topics: sensors/#
          │
          │  MQTT subscribe
          ▼
[Linux C — данные и визуализация]
  Telegraf  → парсит JSON, пишет в InfluxDB
  InfluxDB  → хранит временные ряды
  Grafana   → строит графики (http://localhost:3000)
```

Все контейнеры объединены в общую Docker-сеть `iot_network`.

---

## 3. Структура проекта

```
dockerPractice/
├── linux_a/
│   ├── simulator/
│   │   ├── sensor.py          — базовый класс Sensor + 4 подкласса
│   │   ├── main.py            — MQTT-клиент
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   └── docker-compose.yml     — 6 контейнеров датчиков
├── linux_b/
│   ├── mosquitto/
│   │   └── mosquitto.conf
│   └── docker-compose.yml
├── linux_c/
│   ├── telegraf/
│   │   └── telegraf.conf
│   ├── grafana/
│   │   └── provisioning/datasources/influxdb.yaml
│   └── docker-compose.yml
├── imgs/
├── explanations.md
└── report.md
```

---

## 4. Реализация

### 4.1 Симулятор датчиков (`linux_a/simulator/sensor.py`)

Базовый абстрактный класс `Sensor` и четыре конкретных подкласса:

```python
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
    unit = "C"          # диапазон: -10 … 50°C

class PressureSensor(Sensor):
    unit = "hPa"        # диапазон: 950 … 1080 hPa

class CurrentSensor(Sensor):
    unit = "A"          # диапазон: 0 … 20 A

class HumiditySensor(Sensor):
    unit = "%"          # диапазон: 0 … 100%
```

### 4.2 MQTT-клиент (`linux_a/simulator/main.py`)

Настраивается через переменные окружения:

| Переменная | Описание | По умолчанию |
|-----------|---------|-------------|
| `SIM_TYPE` | Тип датчика | `temperature` |
| `SIM_NAME` | Имя датчика (попадает в топик) | `sensor_1` |
| `SIM_HOST` | Адрес брокера | `mosquitto` |
| `SIM_PORT` | Порт брокера | `1883` |
| `SIM_PERIOD` | Период публикации (секунды) | `2.0` |

Топик публикации: `sensors/{type}/{name}`, например `sensors/temperature/temp_1`.

Реализован механизм повторных попыток подключения (15 попыток с интервалом 3 секунды) на случай если брокер ещё не поднялся.

### 4.3 Dockerfile (`linux_a/simulator/Dockerfile`)

```dockerfile
FROM python:3.12-alpine3.19
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

Образ опубликован на Docker Hub: `rodjonn/kulakov-sensor-simulator:latest`

### 4.4 Docker Compose — Linux A (`linux_a/docker-compose.yml`)

Шесть контейнеров из одного образа с разными переменными окружения:

```yaml
services:
  temp_1:
    image: rodjonn/kulakov-sensor-simulator:latest
    container_name: sensor_temp_1
    environment:
      - SIM_TYPE=temperature
      - SIM_NAME=temp_1
      - SIM_PERIOD=2
    networks:
      - iot_network

  pressure_1:
    image: rodjonn/kulakov-sensor-simulator:latest
    container_name: sensor_pressure_1
    environment:
      - SIM_TYPE=pressure
      - SIM_NAME=pressure_1
      - SIM_PERIOD=5
    networks:
      - iot_network
  # ... и ещё 4 контейнера
```

### 4.5 Mosquitto (`linux_b/mosquitto/mosquitto.conf`)

```
listener 1883
allow_anonymous true
```

### 4.6 Docker Compose — Linux B (`linux_b/docker-compose.yml`)

```yaml
services:
  mosquitto:
    image: eclipse-mosquitto:2.0
    container_name: mosquitto
    ports:
      - "1883:1883"
    volumes:
      - ./mosquitto/mosquitto.conf:/mosquitto/config/mosquitto.conf
    networks:
      - iot_network
```

### 4.7 Telegraf (`linux_c/telegraf/telegraf.conf`)

```toml
[[inputs.mqtt_consumer]]
  servers = ["tcp://mosquitto:1883"]
  topics = ["sensors/#"]
  data_format = "json"
  json_name_key = "type"
  tag_keys = ["sensor_id", "type", "unit"]
  json_time_key = "timestamp"
  json_time_format = "2006-01-02T15:04:05"

[[outputs.influxdb]]
  urls = ["http://influxdb:8086"]
  database = "sensors"
```

### 4.8 Docker Compose — Linux C (`linux_c/docker-compose.yml`)

```yaml
services:
  influxdb:
    image: influxdb:1.8
    environment:
      - INFLUXDB_DB=sensors
    volumes:
      - influxdb_data:/var/lib/influxdb

  telegraf:
    image: telegraf:1.28
    volumes:
      - ./telegraf/telegraf.conf:/etc/telegraf/telegraf.conf:ro

  grafana:
    image: grafana/grafana:10.2.0
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/provisioning:/etc/grafana/provisioning
```

---

## 5. Результаты

### 5.1 Запущенные контейнеры (`docker ps`)

Все 6 контейнеров датчиков запущены из образа `rodjonn/kulakov-sensor-simulator:latest`.

![docker ps — список контейнеров](imgs/screen1.png)

### 5.2 Образ на Docker Hub

Образ `rodjonn/kulakov-sensor-simulator:latest` успешно опубликован. Размер: 23.37 MB.

![Docker Hub — образ](imgs/screen2.png)

### 5.3 Логи датчика температуры

Контейнер `sensor_temp_1` подключился к брокеру и публикует JSON-данные в топик `sensors/temperature/temp_1` каждые 2 секунды.

![Логи sensor_temp_1](imgs/screen3.png)

### 5.4 График данных в Grafana

Grafana отображает данные температуры из InfluxDB в реальном времени. Значения находятся в диапазоне 12–26°C, что соответствует работе симулятора `TemperatureSensor`.

![Grafana — график температуры](imgs/screen4.png)

### 5.5 Логи брокера Mosquitto

Mosquitto принял подключения от всех 6 датчиков и от Telegraf-Consumer. Все клиенты успешно зарегистрированы на порту 1883.

![Логи Mosquitto](imgs/screen5.png)

---

## 6. Порядок воспроизведения

```bash
# 1. Создать сеть
docker network create iot_network

# 2. Запустить брокер (Linux B)
cd linux_b && docker compose up -d

# 3. Запустить базу данных и визуализацию (Linux C)
cd linux_c && docker compose up -d

# 4. Загрузить образ с Docker Hub и запустить датчики (Linux A)
cd linux_a && docker compose up -d

# 5. Открыть Grafana
# http://localhost:3000  (логин: admin, пароль: admin)
```

---

## 7. Выводы

В ходе практической работы была развёрнута система сбора и визуализации IoT-данных на базе Docker:

- Написан симулятор датчиков на Python с базовым классом `Sensor` и четырьмя подклассами (температура, давление, ток, влажность)
- Образ опубликован на Docker Hub (`rodjonn/kulakov-sensor-simulator:latest`) и используется для запуска 6 контейнеров с разными конфигурациями через переменные окружения
- MQTT-брокер Mosquitto принимает сообщения от всех датчиков на порту 1883
- Telegraf подписывается на все топики (`sensors/#`), парсит JSON и записывает данные в InfluxDB
- Grafana строит графики в реальном времени по данным из InfluxDB
