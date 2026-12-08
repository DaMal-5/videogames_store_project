# Проект "магазин видеоигр"

Веб-приложение на django, включает: каталог игр, аккаунты, покупка без оплаты, библиотека, обзоры и друзья

## Использовались:
Python 3.13, Django 5.2, PostgreSQL 17, Docker Compose, uv.

## Запуск
1. `Copy-Item .env.example .env` (powershell) или `cp .env.example .env`
2. `docker compose up -d --build`
3. Открыть http://localhost:8000

## Проверка
- `docker compose ps` — сервис db в состоянии healthy, web запущен
- `docker compose exec web python manage.py check --database default`

Миграции на этапе каркаса не применяются: модели появятся в следующих шагах.

## Остановка
- `docker compose down` — остановить, данные БД сохраняются в томе
- `docker compose down -v` — остановить и удалить данные БД

## Зависимости
Описаны в `pyproject.toml`, точные версии — в `uv.lock`. `requirements.txt` выгружается командой:
`uv export --locked --no-hashes --no-dev --no-emit-project -o requirements.txt`.