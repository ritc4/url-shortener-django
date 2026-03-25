# URL Shortener API (Django)

Микросервис для сокращения ссылок (аналог bitly), реализованный в рамках тестового задания **Junior ETL Developer**.

Реализовано по условию:

1. `POST /shorten` — принимает длинную ссылку, возвращает короткий идентификатор.
2. `GET /{short_id}` — редиректит на оригинальную ссылку.
3. Счётчик переходов по каждой ссылке хранится в БД и увеличивается при каждом `GET /{short_id}`.
4. `GET /stats/{short_id}` — возвращает количество переходов по ссылке.
5. Написаны unit‑тесты на основную логику.

---

## Технологии

- Python 3.12  
- Django 6.x  
- Django REST Framework  
- PostgreSQL  
- python-decouple (настройки через `.env`)  
- Docker + docker-compose (для удобного запуска, опционально)

---

## Структура проекта

Упрощённо:

```text
url-shortener-django/
├─ api/
│  ├─ __init__.py
│  ├─ serializers.py       # DRF-сериализаторы
│  ├─ urls.py              # маршруты API (shorten, redirect, stats)
│  └─ views.py             # DRF-вьюхи: ShortenView, RedirectView, StatsView
├─ shortener/
│  ├─ models.py            # модель URL (original_url, short_id, clicks)
│  ├─ services.py          # бизнес-логика (URLShortenerService)
│  ├─ tests.py             # unit-тесты
│  └─ ...
├─ shortener_project/
│  ├─ settings/
│  │  ├─ base.py           # базовые настройки
│  │  ├─ local.py          # локальные настройки (используются в README)
│  ├─ urls.py              # подключение api.urls
│  └─ ...
├─ manage.py
├─ requirements.txt
├─ Dockerfile
├─ docker-compose.yml
├─ LICENSE
├─ .env
└─ README.md
```

---

## API эндпоинты

### 1. POST `/shorten`

Создание короткой ссылки.

**Запрос:**

```http
POST /shorten/
Content-Type: application/json

{
  "original_url": "https://example.com"
}
```

**Ответ (201 Created):**

```json
{
  "short_id": "AbCd1234",
  "original_url": "https://example.com"
}
```

---

### 2. GET `/{short_id}`

Редирект на оригинальную ссылку и инкремент счётчика переходов.

**Запрос:**

```http
GET /AbCd1234
```

**Ответ:**

- HTTP 307 Temporary Redirect
- Заголовок `Location: https://example.com`

Каждый запрос по этому адресу увеличивает поле `clicks` в БД на 1.

---

### 3. GET `/stats/{short_id}`

Получение статистики по конкретной ссылке.

**Запрос:**

```http
GET /stats/AbCd1234/
```

**Ответ (200 OK):**

```json
{
  "short_id": "AbCd1234",
  "clicks": 5
}
```

---

## Настройка окружения

### 1. Клонирование репозитория

```bash
git clone https://github.com/ritc4/url-shortener-django.git
cd url-shortener-django
```

### 2. Виртуальное окружение (для локального запуска без Docker)

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

---

## Конфигурация через `.env`

В корне проекта создайте файл `.env`. Файл сделан универсальным: один и тот же используется и локально, и в Docker. Логика выбора хоста БД (localhost/db) реализована в `settings.local.py`.

### Пример `.env` (универсальный)

```env
DJANGO_SECRET_KEY=your_secret_key
DJANGO_DEBUG=True

# Режим работы: local или docker
RUN_ENV=local

# Настройки БД для Django
DB_NAME=shortdb
DB_USER=shortuser
DB_PASSWORD=shortpass
# DB_HOST специально не задаём — выбирается автоматически (localhost или db)
DB_PORT=5432

# Настройки для контейнера Postgres (используются docker-compose)
POSTGRES_DB=shortdb
POSTGRES_USER=shortuser
POSTGRES_PASSWORD=shortpass
```

### Настройки `shortener_project/settings/local.py`

```python
from .base import *
from decouple import config

SECRET_KEY = config('DJANGO_SECRET_KEY')
DEBUG = config('DJANGO_DEBUG', default=True, cast=bool)

ADMINS = [('Kuksin Alexandr', 'ritc4@rambler.ru')]

# Режим запуска: local или docker
RUN_ENV = config('RUN_ENV', default='local')

if RUN_ENV == 'docker':
    default_db_host = 'db'        # имя сервиса БД в docker-compose
else:
    default_db_host = 'localhost' # локальный запуск

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='shortdb'),
        'USER': config('DB_USER', default='shortuser'),
        'PASSWORD': config('DB_PASSWORD', default='shortpass'),
        'HOST': config('DB_HOST', default=default_db_host),
        'PORT': config('DB_PORT', default='5432'),
    }
}
```

---


## Локальный запуск (без Docker)

> ВАЖНО: для локального запуска без Docker на вашей машине должен быть
> установлен и запущен PostgreSQL (например, PostgreSQL 14+).

### 1. Создание базы данных PostgreSQL

Убедитесь, что PostgreSQL установлен и запущен.

Примеры установки:

- Ubuntu/Debian: `sudo apt install postgresql postgresql-contrib`
- macOS (Homebrew): `brew install postgresql`
- Windows: установщик с https://www.postgresql.org/download/

После установки подключаемся к PostgreSQL:

```bash
sudo -u postgres psql
```

В консоли `psql`:

```sql
CREATE ROLE shortuser WITH LOGIN PASSWORD 'shortpass';
CREATE DATABASE shortdb OWNER shortuser;
ALTER ROLE shortuser CREATEDB;
\q
```

Убедитесь, что в `.env` указано:

```env
RUN_ENV=local
DB_NAME=shortdb
DB_USER=shortuser
DB_PASSWORD=shortpass
DB_PORT=5432
# DB_HOST можно не указывать — по умолчанию localhost
```

### 2. Миграции и тесты

```bash
python manage.py makemigrations --settings=shortener_project.settings.local
python manage.py migrate --settings=shortener_project.settings.local

# Запуск тестов
python manage.py test --settings=shortener_project.settings.local
```

### 3. Создание суперпользователя (опционально, для админки)

```bash
python manage.py createsuperuser --settings=shortener_project.settings.local
```

### 4. Запуск сервера разработки

```bash
python manage.py runserver 0.0.0.0:8000 --settings=shortener_project.settings.local
```

Приложение будет доступно по адресу:  
`http://127.0.0.1:8000/`

---

## Запуск через Docker / docker-compose

Для удобства запуска подготовлены:

- `Dockerfile` — сборка образа приложения;
- `docker-compose.yml` — сервисы `db` (Postgres) и `web` (Django).

### Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV DJANGO_SETTINGS_MODULE=shortener_project.settings.local

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

### docker-compose.yml

```yaml
services:
  db:
    image: postgres:16
    env_file:
      - .env
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  web:
    build: .
    env_file:
      - .env
    environment:
      RUN_ENV: docker   # переключаем режим, чтобы Django ходил к хосту 'db'
    depends_on:
      - db
    ports:
      - "8000:8000"

volumes:
  pgdata:
```

### Шаги запуска через Docker

1. Убедитесь, что `.env` создан, как в примере выше.

2. Соберите и запустите контейнеры:

```bash
docker-compose up --build
```

или в фоне:

```bash
docker-compose up --build -d
```

3. После старта контейнеров примените миграции в контейнере `web`:

```bash
docker-compose exec web python manage.py migrate --settings=shortener_project.settings.local
```

4. (Опционально) Запустите тесты внутри контейнера:

```bash
docker-compose exec web python manage.py test --settings=shortener_project.settings.local
```

5. Приложение будет доступно по адресу:  
`http://localhost:8000/`

### Примеры проверки в Docker

Создание короткой ссылки:

```bash
curl -i -X POST http://localhost:8000/shorten/ \
  -H "Content-Type: application/json" \
  -d '{"original_url": "https://example.com"}'
```

Редирект по короткой ссылке (`short_id` из ответа):

```bash
curl -i http://localhost:8000/<short_id>
```

Статистика по ссылке:

```bash
curl -i http://localhost:8000/stats/<short_id>/
```

---

## Тесты

Тесты находятся в `shortener/tests.py` и покрывают основную логику:

- создание короткой ссылки (`POST /shorten`);
- редирект по короткой ссылке и инкремент счётчика (`GET /{short_id}`);
- инкремент счётчика на уровне сервисного слоя (`URLShortenerService`).

Запуск тестов локально:

```bash
python manage.py test --settings=shortener_project.settings.local
```

Запуск тестов внутри Docker:

```bash
docker-compose exec web python manage.py test --settings=shortener_project









## Какой способ запуска выбрать

- Если у вас **нет PostgreSQL** и вы не хотите его настраивать —
  используйте запуск через **Docker / docker-compose**:
  - `docker-compose up --build`
  - `docker-compose exec web python manage.py migrate --settings=shortener_project.settings.local`

- Если у вас уже установлен PostgreSQL локально или вы хотите
  разворачивать проект без Docker — следуйте разделу
  «Локальный запуск (без Docker)»:
  - настроить PostgreSQL и создать БД/пользователя;
  - `python manage.py migrate --settings=shortener_project.settings.local`;
  - `python manage.py runserver 0.0.0.0:8000 --settings=shortener_project.settings.local`.
