# Zayavka Demo

[![CI](https://github.com/Vaseliy/zayavka/actions/workflows/ci.yml/badge.svg)](https://github.com/Vaseliy/zayavka/actions/workflows/ci.yml)

**Live demo:** https://https://zayavka-kwzn.onrender.com

## Проблема

Малый бизнес теряет заявки: клиент оставляет форму, владелец видит письмо через час, переносит вручную в таблицу, забывает перезвонить. Заявка «остывает» или теряется совсем.

## Решение

Форма → FastAPI → PostgreSQL → уведомление в Telegram → админка со статусами. Владелец видит заявку в мессенджере через секунды и ведёт её по статусам в одном месте.

## Стек

Python 3.11, FastAPI, SQLAlchemy 2.0, PostgreSQL, Alembic, JWT (python-jose), Jinja2, Docker, pytest.

## Архитектура

Browser -> FastAPI -> PostgreSQL
                  |
                  +-> Telegram Bot API

Admin -> FastAPI -> PostgreSQL (JWT в HttpOnly cookie)

## Принятые решения

- **JWT в HttpOnly cookie, а не localStorage** — защита от XSS. Админка серверная, поэтому cookie удобнее Bearer-заголовка.
- **Alembic вместо create_all** — схема версионируется, откат возможен, в команде миграции — стандарт.
- **pbkdf2_sha256 вместо bcrypt** — без нативных зависимостей и конфликтов версий, достаточно для демо.
- **Уведомление в Telegram не блокирует ответ** — при недоступности API заявка всё равно сохраняется (ошибка логируется).

## Запуск локально

cp .env.example .env
docker compose up --build

- http://localhost:8000 — форма
- http://localhost:8000/admin — админка (логин из .env)

## Тесты

pytest -q

5 тестов: создание заявки, валидация, защита админки, логин, смена статуса.

## Что дальше

- Google Sheets-дубль заявки
- Rate limiting на /api/leads
- Метрики и алерты
