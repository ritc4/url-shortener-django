from .base import *
from decouple import config


# Секретный ключ из .env
SECRET_KEY = config('SECRET_KEY')

DEBUG = True
ADMINS = [('Kuksin Alexandr', 'ritc4@rambler.ru'),]
ALLOWED_HOSTS = []



# Режим запуска: local или docker
RUN_ENV = config("RUN_ENV", default="local")

if RUN_ENV == "docker":
    default_db_host = "db"        # имя сервиса в docker-compose
else:
    default_db_host = "localhost" # локальный запуск



DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql', 
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default=default_db_host),
        'PORT': config('DB_PORT'),
    }
}