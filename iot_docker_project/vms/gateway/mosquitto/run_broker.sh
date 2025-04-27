#!/bin/bash

# Проверяем, существует ли папка для монтирования (рядом со скриптом)
CONFIG_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ ! -f "${CONFIG_DIR}/mosquitto.conf" ]; then
    echo "Ошибка: Файл mosquitto.conf не найден в ${CONFIG_DIR}"
    exit 1
fi

echo "Запуск контейнера Mosquitto..."

docker run -d \
  -p 1883:1883 \
  -v "${CONFIG_DIR}":/mosquitto/config \
  --name broker \
  --restart unless-stopped \
  eclipse-mosquitto:latest

echo "Проверка статуса..."
sleep 2
docker ps -f name=broker