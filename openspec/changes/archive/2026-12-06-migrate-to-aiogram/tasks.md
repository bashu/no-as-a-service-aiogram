# Tasks

## 1. Зависимости

- [x] 1.1 В `pyproject.toml` заменить `python-telegram-bot[rate-limiter]>=22.8` на `aiogram>=3.34`, выполнить `uv lock` и `uv sync`. Проверка: `uv run python -c "import aiogram"` проходит, а `uv pip show python-telegram-bot` сообщает, что пакет не установлен.

## 2. Диспетчер, расширения и тесты

Все подпакеты `bot/extensions/` импортируются при сборке диспетчера, поэтому переводятся вместе. Тесты на них пишутся в этой же группе.

- [x] 2.1 Создать `bot/filters.py` с фильтрами «сообщение от человека» и «текст начинается с команды» (design, решения 3 и 4). Проверка: модуль импортируется без побочных действий.
- [x] 2.2 Переписать `bot/application.py`: `create_dispatcher() -> Dispatcher` применяет фильтр «только люди» к `dispatcher.message` и вызывает `register_extensions`. Переписать `bot/extensions/__init__.py`: `register(dispatcher)` вместо `register(application)`. Проверка: `uv run python -c "from bot.application import create_dispatcher; create_dispatcher(); create_dispatcher()"` создаёт два диспетчера без ошибок и без обращения к сети.
- [x] 2.3 Перевести `bot/extensions/commands/` на `Router` и `Command(..., ignore_case=True)`, ответы через `message.reply`. Текст `/start` сохранить без изменений. Проверка: тесты из 2.7.
- [x] 2.4 Перевести `bot/extensions/messages/`: личные сообщения и упоминания в группах, сравнение с `@{username}` через `casefold`, исключение команд фильтром из 2.1. Класс `Human` удалить, так как фильтр перенесён в `bot/filters.py`. Проверка: тесты из 2.6 и 2.8.
- [x] 2.5 Перевести `bot/extensions/inline/` на `InlineQueryResultArticle` и `answer(..., cache_time=0)`, по-прежнему с тремя разными причинами. Проверка: тест из 2.9.
- [x] 2.6 Переписать `tests/conftest.py` на aiogram по design, решение 6: `offline` без изменений, фикстуры `dispatcher` и `bot` с подменой `Bot.__call__` и закрытием сессии, callable-фикстура `group_message_sender`. Перенести `tests/extensions/test_messages.py` без изменения сценариев. Проверка: `uv run python -m pytest tests/extensions/test_messages.py`, все прежние сценарии проходят.
- [x] 2.7 Добавить `tests/extensions/test_commands.py`: на `/no`, `/NO` и `/no@no_telegram_bot` приходит один ответ; на `/no@other_bot` ответа нет; на `/no` и `/start` от анонимного администратора и канала ответа нет (параметризация по отправителю); ответ на `/start` содержит `@no_telegram_bot`. Проверка: `uv run python -m pytest tests/extensions/test_commands.py` проходит.
- [x] 2.8 Дополнить `tests/extensions/test_messages.py` сценариями личного чата: на обычное сообщение приходит один ответ из `REASONS`, на `/unknown` ответа нет, на сообщение от бота ответа нет. Проверка: `uv run python -m pytest tests/extensions/test_messages.py` проходит.
- [x] 2.9 Добавить `tests/extensions/test_inline.py`: ответ на inline-запрос содержит три разные причины из `REASONS`, у каждой заголовок совпадает с отправляемым текстом, `cache_time == 0`. Проверка: `uv run python -m pytest tests/extensions/test_inline.py` проходит.

## 3. Точка входа и документация

- [x] 3.1 Переписать `bot/__main__.py`: чтение `.env` и `TELEGRAM_TOKEN` через `environs`, настройка `logging`, создание `Bot(token)` и `create_dispatcher().start_polling(bot)`. Убрать приглушение `httpx`. Проверка: `env -u TELEGRAM_TOKEN uv run python -m bot` из каталога без `.env` завершается ошибкой о незаданной переменной, без сетевых запросов.
- [x] 3.2 Обновить раздел «Customizing» в `README.md`: `register(dispatcher)` и роутеры aiogram вместо `register(application)`. Проверка: в README не осталось упоминаний python-telegram-bot и `Application`.

## 4. Итоговая проверка

- [x] 4.1 Прогнать весь набор: `uv run python -m pytest` и `tox` (py314, py315 при наличии интерпретатора). Проверка: все тесты проходят, сетевых обращений нет.
- [x] 4.2 Собрать Docker-образ: `docker build -t no-as-a-service-aiogram .`. Проверка: сборка проходит, а `docker run --rm no-as-a-service-aiogram` без токена завершается ошибкой о `TELEGRAM_TOKEN`.
- [x] 4.3 Ручная проверка с настоящим токеном (выполняет владелец): личное сообщение, упоминание в группе, `/no`, `/start`, inline-режим. Проверка: поведение соответствует спецификациям.

## Workflow follow-up

- Архивировать изменение после проверки владельцем.
- Отдельными изменениями: ограничитель частоты исходящих запросов и маскировка токена в журнале.
