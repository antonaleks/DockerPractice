# Используем легковесный базовый образ Python
FROM python:3.9-slim

# Устанавливаем рабочую директорию в контейнере
WORKDIR /app

# Копируем файл с зависимостями и устанавливаем их
COPY sensor_app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения в рабочую директорию контейнера
COPY sensor_app/ .

# Команда, которая будет выполняться при запуске контейнера
CMD ["python", "sensor_simulator.py"]