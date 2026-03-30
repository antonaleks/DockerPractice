import time
import random
import math

# Общий класс
class Sensor: 
    def __init__(self, name, sensor_type, formula_type, birthday_day, birthday_month, 
                 birth_year, min_value, max_value, unit_of_measurement):
    
        self.name = name # имя датчика
        self.sensor_type = sensor_type # тип датчика
        self.formula_type = formula_type # способ генераци (случайные значения, синусоида, тренд, день рождения)
        self.birthday_day = birthday_day # день рождения
        self.birthday_month = birthday_month # месяц рождения
        self.birth_year = birth_year # год рождения
        self.min_value = min_value # мин. диапозон значений
        self.max_value = max_value # макс. диапозое значений
        self.unit_of_measurement = unit_of_measurement # един. измерения
        
        self.value = (self.min_value + self.max_value) / 2 # последнее значение с датчика
        self.direction = 1 # 1 и -1 направление изменения в режиме тренд
        
    def generate_value(self): 
        now = time.time() # текущее время в секундах

        if self.formula_type == "random": # берем случаной число между min и max
            value = random.uniform(self.min_value, self.max_value)
        
        elif self.formula_type == "sinusoidal": 
            amplitude = (self.max_value - self.min_value) / 2
            value = ((self.min_value + self.max_value) / 2) + amplitude + math.sin(now / 60)
        
        elif self.formula_type == "trend":
            value = self.last_value + random.uniform(0.1, 0,5) * self.direction
            
            if value >= self.max_value:
                value = self.max_value
                self.direction = -1

            if value <= self.min_value:
                value = self.min_value
                self.direction = 1
    
        elif self.formula_type == "birthday": 
             value = self.birthday_day + (self.birthday_month + self.birth_year)/10

        else:
            value = random.uniform(self.min_value, self.max_value)
    
        # проверяем, не вышло ли значение за пределы допустимого диапазона
        if value < self.min_value: 
            value = self.min_value
        elif value > self.max_value:
            value = self.max_value
        
        # сохраняем последние значение
        self.last_value = value

        # округляем до 2 знаков после запятой
        return round(value, 2) 
    
class PressureSensor(Sensor):
    def __init_(self, name, sensor_type, formula_type, 
                birthday_day, birthday_month, birth_year):
        super().__init__(name = name, 
                         sensor_type = "pressure", 
                         formula_type = formula_type, 
                         birthday_day = birthday_day, 
                         birthday_month = birthday_month, 
                         birth_year = birth_year, 
                         min_value = 0.1, 
                         max_value = 200.0,
                         unit_of_measurement="kPa",
                        )
    
class TemperatureSensor(Sensor):
    def __init__(self, name, sensor_type, formula_type,
                 birthday_day, birthday_month, birth_year):
            super().__init__(name = name,
                            formula_type=formula_type,
                            sensor_type="temperature",
                            birthday_day=birthday_day,
                            birthday_month=birthday_month,
                            birth_year=birth_year,
                            min_value=-40.0,
                            max_value=50.0,
                            unit_of_measurement="C"
                            )

class HumiditySensor(Sensor):
    def __init__(self, name, sensor_type, formula_type,
                 birthday_day, birthday_month, birth_year):
            super().__init__(name = name,
                            formula_type=formula_type,
                            sensor_type="humidity",
                            birthday_day=birthday_day,
                            birthday_month=birthday_month,
                            birth_year=birth_year,
                            min_value=0.0,
                            max_value=100.0,
                            unit_of_measurement="%"
                            )

class CurrentSensor(Sensor):
     def __init__(self, name, sensor_type, formula_type,
                 birthday_day, birthday_month, birth_year):
            super().__init__(name = name,
                            formula_type=formula_type,
                            sensor_type="current",
                            birthday_day=birthday_day,
                            birthday_month=birthday_month,
                            birth_year=birth_year,
                            min_value=0.0,
                            max_value=100.0,
                            unit_of_measurement="A"
                            )

SENSOR_CLASSES = {
    "pressure": PressureSensor,
    "temperature": TemperatureSensor,
    "humidity": HumiditySensor,
    "current": CurrentSensor
}
