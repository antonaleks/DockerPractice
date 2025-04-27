# Используем официальный образ Python 3.9 slim как базовый
FROM python:3.9-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем скрипт симулятора в рабочую директорию
COPY simulator.py .

# Указываем команду для запуска скрипта при старте контейнера
CMD ["python", "simulator.py"]
