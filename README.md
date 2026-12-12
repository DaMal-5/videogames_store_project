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

## Магазин (этап 2)

Что работает: список желаемого, корзина в сессии, учебное оформление заказа (без оплаты), библиотека, история заказов.

### Маршруты

| Адрес | Что открывается |
|---|---|
| `/wishlist/` | Список желаемого (нужен вход) |
| `/cart/` | Корзина (гость тоже может её наполнять) |
| `/checkout/` | Подтверждение покупки (нужен вход) |
| `/library/` | Библиотека (нужен вход) |
| `/orders/` | История заказов (нужен вход) |
| `/orders/<id>/` | Детали своего заказа (чужой даёт 404) |

Действия «добавить» и «удалить» выполняются только через POST.

### Проверка покупки

```
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_demo
docker compose exec web python manage.py test
```

Затем зарегистрируйтесь, добавьте игры в корзину, подтвердите покупку и откройте `/library/` и `/orders/`.

### Как использовать owns_game в следующих этапах

```python
from store.services import owns_game

if owns_game(request.user, game):
    ...
```

Функция возвращает True, если игра есть в библиотеке пользователя, а для гостя всегда False. В `store` нельзя импортировать `community`: зависимости идут только в одну сторону (accounts и catalog, затем store, затем community).

### Снятие игры с продажи

- Игру не удаляют, а снимают с продажи: `is_active = False` (в админке).
- Игры с покупками защищены от удаления (PROTECT).
- Снятая игра пропадает из каталога, её карточка даёт 404, в корзине она помечается как недоступная и не покупается.
- У тех, кто уже купил игру, она остаётся в библиотеке и в истории заказов, цена в заказе не меняется.
