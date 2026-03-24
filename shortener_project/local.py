from .base import *
from decouple import config


# Секретный ключ из .env
SECRET_KEY = config('SECRET_KEY')

DEBUG = True
ADMINS = [('Kuksin Alexandr', 'ritc4@rambler.ru'),]
ALLOWED_HOSTS = []

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql', 
        'NAME': config('shortdb'),
        'USER': config('shortuser'),
        'PASSWORD': config('shortpas'),
        'HOST': 'localhost',
        'PORT': 5432,
    }
}