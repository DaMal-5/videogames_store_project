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


## Приложение store (этап 2)

| Модель | Таблица в БД | Поля | Ограничения |
|---|---|---|---|
| LibraryEntry | store_libraryentry | user, game, acquired_at | уникальная пара user + game; game защищён от удаления (PROTECT) |
| WishlistEntry | store_wishlistentry | user, game, created_at | уникальная пара user + game |
| Order | store_order | user, created_at | - |
| OrderItem | store_orderitem | order, game, unit_price | уникальная пара order + game; unit_price не меньше 0; game защищён от удаления (PROTECT) |

Пояснения:

- `unit_price` - цена на момент покупки. Она копируется из `Game.price` при оформлении заказа и потом не меняется.
- Игру, которая есть в заказах или библиотеках, нельзя удалить. Её снимают с продажи через `Game.is_active`.
- Корзина в базе не хранится: в сессии лежит только список ID игр (ключ `cart_game_ids`).
- `store.services.owns_game(user, game)` возвращает True, если игра есть в библиотеке пользователя. Для гостя всегда False.

## Приложение community: обзоры (этап 3)

| Модель | Таблица в БД | Поля | Ограничения |
|---|---|---|---|
| Review | community_review | user, game, body, recommended, created_at, updated_at | уникальная пара user + game |

Пояснения:

- Автор и игра определяются сервером (из `request.user` и адреса), а не из формы.
- Писать обзор может только владелец игры (`store.services.owns_game`).
- Длина текста обзора ограничена 2000 символами в форме.
- Если пользователь удалён, его обзоры удаляются вместе с ним.
## Приложение community: дружба (этап 3)

| Модель | Таблица в БД | Поля | Ограничения |
|---|---|---|---|
| Friendship | community_friendship | user_low, user_high, requested_by, status, created_at | уникальная пара user_low + user_high; user_low.id < user_high.id; requested_by входит в пару; status: pending или accepted |

Пояснения:

- Пара пользователей хранится один раз: меньший ID всегда в `user_low`, поэтому заявки A→B и B→A не создают две записи.
- `requested_by` - кто отправил заявку. Принять или отклонить её может только второй участник пары.
- Отклонение заявки и удаление из друзей удаляют запись. После этого заявку можно отправить заново.