# TeamFinder — Вариант 3: Навыки проектов

**Автор:** [nobodnone](https://github.com/nobodnone/)

Веб-приложение для поиска команды: публикуйте проекты, указывайте необходимые навыки, находите участников.

---

## Особенности варианта 3

- К каждому проекту можно привязать список **необходимых навыков** (`Skill`).
- На странице списка проектов работает **фильтрация по навыкам** (`?skill=<название>`).
- Автор проекта может добавлять и удалять навыки прямо на странице проекта без перезагрузки.
- Список участников доступен без фильтрации по навыкам (в отличие от варианта 2).

---

## Стек

- Python 3.11, Django 5.2
- PostgreSQL 16
- Docker + Docker Compose
- Nginx (статика и проксирование)
- Pillow (генерация аватаров), Whitenoise (раздача статики)

---

## Быстрый старт (Docker Compose)

### 1. Склонируйте репозиторий

```bash
git clone https://github.com/nobodnone/
cd team-finder
```

### 2. Создайте `.env`

```bash
cp .env_example .env
```

Откройте `.env` и при необходимости измените значения:

| Переменная          | Назначение                                   | По умолчанию      |
|---------------------|----------------------------------------------|-------------------|
| `DJANGO_SECRET_KEY` | Секретный ключ Django                        | `change_for_safety` |
| `DJANGO_DEBUG`      | Режим отладки (`True`/`False`)              | `True`            |
| `POSTGRES_DB`       | Имя базы данных                              | `team_finder`     |
| `POSTGRES_USER`     | Пользователь БД                              | `team_finder`     |
| `POSTGRES_PASSWORD` | Пароль пользователя БД                       | `team_finder`     |
| `POSTGRES_HOST`     | Хост БД (внутри Docker — `db`)              | `localhost`       |
| `POSTGRES_PORT`     | Порт БД                                      | `5432`            |
| `TASK_VERSION`      | Номер варианта шаблонов (`3`)               | `3`               |

> ⚠️ Для запуска в Docker Compose измените `POSTGRES_HOST=db`.
>
> ⚠️ Порт `POSTGRES_PORT` в `.env` должен совпадать с портом, который слушает
> контейнер БД на хосте (левая часть пары `"5432:5432"` в `docker-compose.yml`,
> секция `db: ports:`). Если меняете порт в `docker-compose.yml`, измените его
> и в `.env`, иначе Django не сможет подключиться к PostgreSQL.

### 3. Запустите контейнеры

```bash
docker compose up -d --build
```

При первом запуске автоматически выполняются:
- `python manage.py migrate`
- `python manage.py loaddata db.json` (тестовые данные)
- `python manage.py collectstatic`

### 4. Откройте приложение

- Сайт: [http://localhost:8000](http://localhost:8000)
- Панель администратора: [http://localhost:8000/admin/](http://localhost:8000/admin/)

---

## Локальный запуск (без Docker)

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt

cp .env_example .env
# Установите POSTGRES_HOST=localhost и запустите PostgreSQL локально

cd backend
python manage.py migrate
python manage.py loaddata db.json
python manage.py runserver
```

---

## Тестовые учётные записи (из db.json)

| Роль           | Email                    | Пароль  |
|----------------|--------------------------|---------|
| Суперпользователь | admin@example.com     | admin123 |
| Пользователь 1 | alice@example.com        | pass1234 |
| Пользователь 2 | bob@example.com          | pass1234 |
| Пользователь 3 | carol@example.com        | pass1234 |

---

## Структура проекта

```
team_finder_var3/
├── backend/
│   ├── core/           # Константы, утилиты, пагинация
│   ├── projects/       # Приложение проектов и навыков
│   ├── users/          # Приложение пользователей
│   ├── static/         # CSS, JS, шрифты, изображения
│   ├── templates_var3/ # HTML-шаблоны (вариант 3)
│   ├── team_finder/    # Настройки Django-проекта
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── nginx/
│   ├── nginx.conf
│   └── Dockerfile
├── docker-compose.yml
├── .env_example
├── setup.cfg           # Конфигурация flake8
└── README.md
```

---

## Остановка

```bash
docker compose down          # остановить контейнеры
docker compose down -v       # остановить и удалить тома (данные БД)
```
