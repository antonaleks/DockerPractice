# ставим легкий python - образ
FROM python:3.11-slim

# создаем рабочую папку
WORKDIR /app

# копируем файл req-s.txt в app
COPY requirements.txt .

# устанавливаем библиотеку paho-mqtt из req-s.txt
RUN pip install --no-cache-dir -r requirements.txt

# копируем код sensor.py и main.py 
COPY app ./app

# при запаске контейнера запустить main.py
CMD ["python", "app/main.py"]
