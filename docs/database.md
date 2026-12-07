# ER-схема и модели

| Таблица ER | Поле ER | Модель | Поле модели | Заметки |
|---|---|---|---|---|
| users | id | accounts.User | id | авто |
| users | name | accounts.User | username | уникальный, вход по нику |
| users | email | accounts.User | email | уникальный, без учёта регистра |
| users | about | accounts.Profile | bio | можно пустое |
| users | region, phone, level | - | - | в контракт этапа 1 не входят |
| games | id | catalog.Game | id | авто |
| games | title | catalog.Game | title | до 255 символов |
| games | author | catalog.Game | developer | до 255 символов |
| games | price | catalog.Game | price | 10,2, не меньше 0 |
| games | year | catalog.Game | release_year | число |
| games | genre | catalog.Game | genre | до 100 символов, есть индекс |
| games | description | catalog.Game | description | можно пустое |
| games | rating, tags | - | - | в контракт этапа 1 не входят |
| - | - | catalog.Game | is_active | новое поле, чтобы снимать игру с продажи |
| - | - | accounts.Profile | user | связь один-к-одному с User |