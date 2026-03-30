
# Отчет по практической работе 

Развертывание системы сбора и визуализации данных на базе Docker, MQTT, InfluxDB, Telegraf и Grafana

Описание проекта:
Симуляторы сенсоров, развернутые в докер контейнерах, публикуют сообщения на Mqtt брокер. Сервис Consumer подписывается на все сообщение, опубликованные в брокере, и заносит их в базу данных временных рядов. Сервис dashboard отображает графики полученных данных от сервисов.
# Предварительные требования

Перед выполнением практической работы №2 следует проверить необходимые требования:
- Три виртуальные машины из прошлой практики "Базовые принципы администрирования Linux": Linux A, Linux B и Linux C.
- Разработку вести в VS Code (с созданным виртуальным окружением) или в другой альтернативной программе;
- Установленные docker и docker compose на каждую ВМ (https://docs.docker.com/engine/install/ubuntu/);
- Репозиторий на Github c двумя ветками: master и develop;
- Установленные Git на каждую ВМ;
- Клонировать репозиторий на каждую ВМ и VS Code (можно по SSH ключам);
- Установить MQTT Explorer с официального сайта (https://mqtt-explorer.com/)
# Linux A (Client)


!!!Перед запуском контейнера, следует отредактировать конфигурационный файл (.env), лежащий в директории vms/client/simulator. В графе "DOCKERHUB_USERNAME" следует указать свой логин в Docker HUB!!!

После этого запустите виртуальную машину и перейдите в рабочую директорию:
```
cd /ВАШ_РЕПОЗИТОРИЙ/vms/client/simulator
```
Запустите контейнеры:
```
sudo docker compose up -d
```
Посмотрите контейнеры с помощью команды:
```
sudo docker compose ps
```

![1](assets/image/Linux%20A%20-%20sudo%20docker%20compose%20ps.png)


# Linux B
_________
Запустите контейнер broker:
```
sudo docker compose up -d
sudo docker compose ps 
```
![2](assets/image/Linux%20B%20-%20creatd%20broker%20container.png)

Проверим с помощью MQTT Explorer:
![3](assets/image/MQTT%20Explorer.png)
# Linux C

Запустите виртуальную машину и перейдите в рабочую директорию:
```
cd /ВАШ_РЕПОЗИТОРИЙ/vms/server
```

Запустите контейнер:

```
sudo docker compose up -d
```

Посмотрите контейнеры:
```
sudo docker compose ps
```

Если они запустились, то следует вести следующие команды, чтобы создать базу данных:

```
sudo docker exec -it influxdb influx
```

```
create database sensors
create user telegraf with password 'telegraf' with all privileges
show users

exit
```
![4](assets/image/Linux%20C%20-%20sudo%20docker%20compose%20ps.png)

Возможно, придется перезапустить контейнер telegraf следующей командой:

```
sudo docker compose restart telegraf
```

Можно просмотреть данные с помощью следующей команды:
```
sudo docker exec -it influxdb influx
use sensors
show measurements
select * from mqtt_consumer limit 5
```

![5](assets/image/Linux%20C%20-%20mqtt%20consumer.png)


# Проверка работы

1. На запущенной ВМ Linux C узнайте IP (Сетевой мост);
2. Откройте браузер (Например, Google Chrome);
3. Перейдите по следующему адресу Grafana: http://<IP_Linux_C_сетовой мост>:3000;
4. Перейдя по ссылке, Вам нужно ввести логин и пароль (admin/admin);
5. Перейдите в  раздел Dashboards:
   
![6](assets/image/Grafana%20-%20Dashboards.png)

6. Откройте его (он загрузится автоматически):
![7](assets/image/Grafana%20-%20Created%20Dashborads.png)
7. Перейдите в дашборд "Docker Pratice": 
![8](assets/image/Grafana%20No%20data.png)
8. Нужно выбрать в каждом панели mqtt_consumer и данные появятся:
![9](assets/image/Grafana%20Data%20Panel.png)
9. Готовый результат:
![10](assets/image/Grafana%20Data.png)
