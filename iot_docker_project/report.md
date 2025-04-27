# Отчет по практической работе: Docker, MQTT, InfluxDB, Grafana

**Цель работы:** Развернуть и настроить систему мониторинга IoT-датчиков с использованием Docker и Docker Compose на трех виртуальных машинах. Система включает симуляторы сенсоров, MQTT-брокер, базу данных временных рядов InfluxDB, сборщик метрик Telegraf и панель визуализации Grafana.

**Используемые инструменты:** VirtualBox, Ubuntu Server 20.04 LTS, Docker, Docker Compose, Python (paho-mqtt), Mosquitto, InfluxDB 1.8, Telegraf 1.29, Grafana.

**Личные данные:**
*   Фамилия: sheptunov
*   День рождения: 20
*   Месяц рождения: 2

---

## 1. Подготовка и Установка Docker

*   **Исходные ВМ:** Использованы три виртуальные машины (Linux A, B, C) с настроенной сетью из предыдущей практики (`192.168.20.0/24` между A и B, `192.168.2.0/24` между B и C).
*   **Установка Docker и Docker Compose:** На каждой из трех виртуальных машин (A, B, C) были выполнены шаги по установке Docker Engine и Docker Compose из официального репозитория Docker.

---

## 2. Настройка Linux B (Gateway) - Mosquitto MQTT Broker

*   **Цель:** Запустить MQTT-брокер для приема сообщений от сенсоров.
*   **Действия:**
    1.  Создана директория `~/mosquitto`.
    2.  Внутри `~/mosquitto` создан файл `mosquitto.conf`:
        ```conf
        # Полный файл: vms/gateway/mosquitto/mosquitto.conf
        allow_anonymous true
        listener 1883
        log_dest stdout
        ```
    3.  Запущен контейнер Mosquitto командой:
        ```bash
        # Находясь в ~
        docker run -d \
          -p 1883:1883 \
          -v $PWD/mosquitto:/mosquitto/config \
          --name broker \
          --restart unless-stopped \
          eclipse-mosquitto:latest
        ```
    4.  Проверен статус контейнера `broker`.
    5.  Открыт порт 1883 в `iptables` на машине B.

*Скриншот команды `docker ps` на машине B, показывающий запущенный контейнер `broker`:*
![Mosquitto PS B](./assets/images/B_mosquitto_ps.png)

*Скриншот MQTT Explorer, показывающий данные с датчиков:*
![MQTT EXPLORER](./assets/images/MQTT.png)

---

## 3. Настройка Linux C (Server) - Мониторинг Стек (InfluxDB, Telegraf, Grafana)

*   **Цель:** Развернуть и настроить компоненты для сбора, хранения и визуализации данных.
*   **Действия:**
    1.  Создана структура папок `~/iot_stack/`, включая `telegraf_config`, `grafana_config/provisioning/datasources`, `grafana_config/provisioning/dashboards`.
    2.  Подготовлен конфигурационный файл `telegraf.conf` (`docker run --rm telegraf:1.29 telegraf config > ...`). Ключевые изменения:
        *   `outputs.influxdb`: `urls = ["http://influxdb:8086"]`, `database = "sensors"`, `username = "telegraf"`, `password = "telegraf"`.
        *   `inputs.mqtt_consumer`: `servers = ["tcp://192.168.20.1:1883"]`, `topics = ["sensors/#"]`, `data_format = "json"`.
    3.  Подготовлены файлы Grafana Provisioning:
        *   `datasources/default.yaml` (настроен на `InfluxDB_Sensors`, тип `influxdb`, `url: http://influxdb:8086`, БД `sensors`, пользователь `telegraf`).
        *   `dashboards/default.yaml` (настроен на загрузку JSON-файлов из `/etc/grafana/provisioning/dashboards`).
    4.  Создан файл `docker-compose.yml` для запуска `influxdb:1.8`, `telegraf:1.29`, `grafana:latest` в общей сети `iot_network` с использованием именованных томов (`influxdb_data`, `grafana_data`) и монтированием конфигураций Telegraf и Grafana Provisioning.
    5.  Стек запущен командой `docker compose up -d`.
    6.  В запущенном контейнере `influxdb` создана база данных и пользователь:
        ```bash
        docker exec -it influxdb influx
        # CREATE DATABASE sensors;
        # CREATE USER telegraf WITH PASSWORD 'telegraf' WITH ALL PRIVILEGES;
        # exit
        ```
    7.  Через веб-интерфейс Grafana (`http://192.168.31.110:3000`) проверен автоматически созданный источник данных `InfluxDB_Sensors`.
    8.  Вручную создан дашборд "Sensor Dashboard" с панелями для отображения данных сенсоров.
    9.  JSON-модель созданного дашборда экспортирована и сохранена в `~/iot_stack/grafana_config/provisioning/dashboards/main_dashboard.json`.
    10. Контейнер Grafana перезапущен (`docker compose restart grafana`) для применения дашборда из файла.

*Конфигурационные файлы доступны в репозитории:*
*   `vms/server/telegraf/telegraf.conf`
*   `vms/server/grafana/provisioning/datasources/default.yaml`
*   `vms/server/grafana/provisioning/dashboards/default.yaml`
*   `vms/server/grafana/provisioning/dashboards/main_dashboard.json`
*   `vms/server/docker-compose.yml`

*Скриншот команды `docker compose ps` на машине C:*
![Stack PS C](./assets/images/C_stack_ps.png)

---

## 4. Настройка Linux A (Client) - Симулятор Сенсоров

*   **Цель:** Создать, упаковать в Docker и запустить симуляторы датчиков, отправляющие данные на MQTT-брокер.
*   **Действия:**
    1.  Создана папка `~/sensor_simulator`.
    2.  Создан файл `requirements.txt` с зависимостью `paho-mqtt`.
    3.  Написан скрипт `simulator.py`, включающий:
        *   Базовый класс `Sensor` и наследников (`TemperatureSensor`, `PressureSensor`, `HumiditySensor`, `VoltageSensor`) с методом `generate_value()`, использующим день рождения (`BIRTH_DAY=20`) как модификатор.
        *   Чтение конфигурации (`SENSOR_TYPE`, `SENSOR_NAME`, `PUBLISH_INTERVAL_SEC`, `MQTT_BROKER_HOST`, `BIRTH_DAY`) из переменных окружения.
        *   Подключение к MQTT-брокеру (`MQTT_BROKER_HOST=192.168.20.1`).
    4.  Создан `Dockerfile` для сборки образа на базе `python:3.9-slim`.
    5.  Собран Docker-образ командой `docker build -t 1337tema/sensor-simulator:latest .`.
    6.  Образ опубликован на Docker Hub командой `docker push 1337tema/sensor-simulator:latest`.
    7.  Создан `docker-compose.yml` для запуска 6 контейнеров из опубликованного образа с разными переменными окружения (`SENSOR_TYPE`, `SENSOR_NAME`, `PUBLISH_INTERVAL_SEC`).
    8.  Контейнеры запущены командой `docker compose up -d`.

*Конфигурационные файлы и скрипт доступны в репозитории:*
*   `vms/client/simulator/simulator.py`
*   `vms/client/simulator/requirements.txt`
*   `vms/client/simulator/Dockerfile`
*   `vms/client/simulator/docker-compose.yml`

*Скриншот команды `docker compose ps` на машине A:*
![Sensors PS A](./assets/images/A_sensors_ps.png)

*Скриншот команды `docker compose logs temp_sensor_1` для одного из сенсоров, показывающий отправку данных:*
![Sensor Log A](./assets/images/A_sensor_log.png)

---

## 5. Тестирование и Верификация

*   **Поток данных:** Проверено, что данные от симуляторов (Linux A) поступают на MQTT-брокер (Linux B), считываются Telegraf (Linux C), сохраняются в InfluxDB (Linux C) и отображаются в Grafana (Linux C).
*   **Дашборд Grafana:** Веб-интерфейс Grafana доступен с хост-машины. Настроенный "Sensor Dashboard" успешно отображает данные от всех 6 запущенных сенсоров в реальном времени.
*   **Сохранение настроек:** Проведена проверка сохранения состояния после перезагрузки всех ВМ. Все контейнеры, настроенные с `restart: unless-stopped`, автоматически запустились. Данные продолжали поступать в Grafana, дашборд был доступен. Именованные тома (`influxdb_data`, `grafana_data`) сохранили данные и настройки.

*Финальный скриншот дашборда Grafana с отображением данных от нескольких сенсоров:*
![Final Grafana Dashboard](./assets/images/C_grafana_dashboard_final1.png)
![Final Grafana Dashboard](./assets/images/C_grafana_dashboard_final2.png)

---

## 6. Выводы

В ходе работы была успешно развернута и настроена комплексная система мониторинга на базе Docker. Настроено взаимодействие между компонентами (симуляторы, MQTT-брокер, Telegraf, InfluxDB, Grafana), расположенными на разных виртуальных машинах. Реализована отправка данных от симуляторов в формате `value` в структурированные топики MQTT. Настроена автоматическая загрузка конфигурации источника данных и дашборда в Grafana с использованием механизма provisioning. Обеспечена персистентность данных и конфигураций с помощью Docker Volumes. Все компоненты успешно взаимодействуют, данные корректно собираются, хранятся и визуализируются. Настройки сохраняются после перезагрузки системы.

---
