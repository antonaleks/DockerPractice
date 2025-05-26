# Отчет по практической работе: Развертывание системы мониторинга IoT с Docker

**Цель работы:** Развернуть и настроить распределенную систему для симуляции, сбора, хранения и визуализации данных от IoT-датчиков с использованием Docker и Docker Compose на трех виртуальных машинах Linux.

**Используемые инструменты:** VirtualBox, Ubuntu Server 24.04 LTS, Docker, Docker Compose, Python 3 (с библиотекой `paho-mqtt`), Mosquitto, InfluxDB 1.8.10, Telegraf, Grafana.

**Личные данные:**
*   Фамилия: ismukhanova
*   День рождения: 13
*   Месяц рождения: 08

---

## 1. Подготовка Инфраструктуры и Установка Docker

*   **Виртуальные машины:** Использованы три виртуальные машины (`Linux-A`, `Linux-B`, `Linux-C`), настроенные в предыдущей лабораторной работе.
*   **Установка Docker и Docker Compose:** На каждой из трех виртуальных машин были выполнены шаги по установке Docker Engine и плагина Docker Compose из официальных репозиториев Docker. Членство текущего пользователя было добавлено в группу `docker` для выполнения команд без `sudo`.
---

## 2. Настройка Linux-B (ismukhanovagateway) - Mosquitto MQTT Broker

*   **Цель:** Развернуть MQTT-брокер для обмена сообщениями между симуляторами и сборщиком данных.
*   **Действия:**
    1.  На `Linux-B` создана директория `~/mosquitto_config`.
    2.  Внутри нее создан файл `mosquitto.conf` со следующей конфигурацией:
        ```conf
        # Полный файл в репозитории: vms/gateway/mosquitto/mosquitto.conf
        persistence true
        persistence_location /mosquitto/data/
        log_dest stdout
        allow_anonymous true
        listener 1883
        ```
    3.  Запущен контейнер Mosquitto с использованием официального образа `eclipse-mosquitto`:
        ```bash
        # На Linux-B
        sudo docker run -d \
          -p 1883:1883 \
          -v /home/ismukhanova_2/mosquitto_config/mosquitto.conf:/mosquitto/config/mosquitto.conf \
          -v /home/ismukhanova_2/mosquitto_data:/mosquitto/data \
          --name mqtt_broker \
          --restart unless-stopped \
          eclipse-mosquitto
        ```
    4.  Проверен статус контейнера `mqtt_broker` и его логи.
    5.  Настроен файрвол `ufw` на `Linux-B` для разрешения входящих соединений на порт `1883/tcp`.
## 3. Настройка Linux-A (ismukhanovaserver) - Симуляторы Сенсоров

![Mosquitto PS B](<./assets/images/B_mosquitto_ps.png>)


*   **Цель:** Создать и запустить Docker-контейнеры, симулирующие отправку данных от различных датчиков на MQTT-брокер.
*   **Действия:**
    1.  На `Linux-A` создана структура директорий `~/sensor_project/sensor_app/`.
    2.  Установлена библиотека `paho-mqtt` для Python.
    3.  Разработан скрипт `sensor_simulator.py` (класс `Sensor`, чтение конфигурации из переменных окружения, подключение к MQTT-брокеру на `Linux-B` (IP `192.168.13.1`), публикация JSON-данных).
    4.  Создан `Dockerfile` на базе `python:3.9-slim`.
    5.  Собран Docker-образ `iasiks/sensor-simulator:latest` (используя твой Docker Hub ID).
    6.  Образ опубликован на Docker Hub.
    7.  Создан `docker-compose.yml` для запуска 6 контейнеров-симуляторов (4 типа датчиков) с разными конфигурациями и опциями `tty: true`, `stdin_open: true`.
    8.  Контейнеры симуляторов запущены (`docker compose up -d`).

![Sensor Log A](<./assets/images/A_sensors_ps.png>)


## 4. Настройка Linux-C - Стек Мониторинга (InfluxDB, Telegraf, Grafana)

*   **Цель:** Развернуть компоненты для сбора, хранения и визуализации данных.
*   **Действия:**
    1.  На `Linux-C` создана структура директорий `~/iot_stack/` с поддиректориями для конфигураций Telegraf и Grafana Provisioning.
    2.  Подготовлен `telegraf.conf` с настройками `outputs.influxdb` (URL `http://influxdb_server:8086`, БД `sensors`, пользователь `telegraf`) и `inputs.mqtt_consumer` (сервер `<IP_Linux_B_в_clientnet>:1883`, топики `sensors/#`, `data_format = "json_v2"` с парсингом `measurement_name_path = "@topic[1]"`).
    3.  Подготовлены файлы Grafana Provisioning: `datasources/influxdb_datasource.yaml` и `dashboards/dashboards_provider.yaml`.
    4.  Создан `docker-compose.yml` для запуска `influxdb:1.8.10`, `telegraf`, `grafana/grafana` в общей сети `iot_monitoring_network` с именованными томами и монтированием конфигураций.
    5.  Стек запущен (`docker compose up -d`).
    6.  В CLI InfluxDB создана база данных `sensors` и пользователь `telegraf` с паролем и правами.
    7.  Проверен источник данных в Grafana и создан дашборд "Мониторинг Сенсоров".
    8.  JSON-модель дашборда экспортирована и добавлена в директорию для provisioning. Grafana перезапущена.

![Stack PS C](<./assets/images/C_stack_ps.png>)



## 5. Результаты и Визуализация

*   **Поток данных:** Данные от симуляторов на `Linux-A` успешно передаются через MQTT-брокер на `Linux-B`, собираются Telegraf на `Linux-C`, сохраняются в InfluxDB и визуализируются в Grafana.
*   **Дашборд Grafana:** Настроенный дашборд "Мониторинг Сенсоров" доступен через веб-интерфейс (`http://192.168.31.102:3000`) и корректно отображает показания всех 6 запущенных симуляторов сенсоров, а также агрегированные значения. Дашборд успешно загружается автоматически благодаря механизму provisioning.
*   **Персистентность:** Данные InfluxDB и конфигурации/дашборды Grafana сохраняются между перезапусками контейнеров. Контейнеры с политикой `restart: unless-stopped` автоматически запускаются после перезагрузки ВМ.

![Final Grafana Dashboard 1](<./assets/images/C_grafana_dashboard_1.png>)

![Final Grafana Dashboard 2](<./assets/images/C_grafana_dashboard_2.png>)

---

## 6. Выводы

В ходе выполнения практической работы была успешно развернута и настроена распределенная система мониторинга IoT-данных с использованием Docker и Docker Compose. Продемонстрирована настройка взаимодействия между симуляторами сенсоров, MQTT-брокером, сборщиком метрик Telegraf, базой данных временных рядов InfluxDB и платформой визуализации Grafana, развернутыми на трех отдельных виртуальных машинах. Реализована автоматическая настройка компонентов Grafana через provisioning. Обеспечена персистентность данных. Все компоненты системы успешно взаимодействуют, данные корректно собираются, хранятся и визуализируются.

---


