# Chufal — бэкенд для мессенджер-приложения

## О проекте

`Chufal` — асинхронный бэкенд на `FastAPI` для чатового сервиса с поддержкой:
- регистрация и авторизация пользователей;
- личных и групповых разговоров;
- истории сообщений;
- поиска по всем сущностям;
- реального обмена сообщениями через WebSocket.

Проект построен по слоёной архитектуре с явным разделением на:
- модели данных (SQLAlchemy);
- репозитории для работы с БД;
- бизнес-логику в сервисах;
- HTTP и WebSocket API.

## Стек технологий

- Python 3.10+
- FastAPI
- Uvicorn
- SQLAlchemy `async` + `asyncpg`
- PostgreSQL
- Alembic
- Pydantic / `pydantic_settings`
- `python-dotenv`
- GitHub Actions для CI/CD

## Архитектура

Основные директории:
- `src/app/base_models.py` — декларативные модели SQLAlchemy для `users`, `conversations`, `messages`, `groups`, `conversation_participants`, `group_members`.
- `src/app/repositories/` — CRUD-операции на уровне доступа к базе.
- `src/app/services/` — бизнес-логика, преобразование DTO, агрегирование данных.
- `src/app/api/v1/` — HTTP- и WebSocket-маршруты.
- `src/database/` — асинхронный движок, сессии и база для миграций.
- `src/settings.py` — загрузка конфигурации из `.env`.

## Функциональные возможности

### Пользователи
- регистрация новых пользователей;
- логин по имени пользователя и паролю;
- получение базовых данных пользователя.

### Обмен сообщениями
- отправка сообщения в разговор через HTTP `POST /add_message`;
- получение списка сообщений разговора `GET /conversations/{conversation_id}/messages`;
- хранение истории с таймстампами и связью с автором.

### Разговоры
- создание разговора (`/conversations/create`) с участниками;
- получение списка чатов пользователя (`/conversations/chats`);
- получение участников разговора (`/conversations/{conversation_id}/members`);
- удаление разговора (`DELETE /conversations/{conversation_id}`).

### Групповые чаты
- создание группового разговора при генерации чата;
- хранение группы и участников в связанных таблицах `groups` и `group_members`.

### Поиск
- поиск по запросу через `GET /search`;
- параметр `limit` для ограничения результатов;
- опциональный `excludeId` для исключения одной записи из выдачи.

### WebSocket
- точка `/ws` для живого обмена сообщениями;
- подписка на разговоры через событие `subscribe`;
- отправка события `new_message` для публикации нового сообщения всем подписанным клиентам;
- вещание сообщений по `conversation_id`.

## API

### HTTP

- `POST /auth/login` — логин пользователя;
- `POST /auth/register` — регистрация пользователя;
- `POST /registration` — альтернативная регистрация пользователя;
- `POST /add_message` — создать сообщение;
- `GET /conversations/chats?user_id=<uuid>` — список чатов пользователя;
- `GET /conversations/{conversation_id}/members` — участники разговора;
- `POST /conversations/create` — создать разговор и добавить участников;
- `GET /conversations/{conversation_id}/messages` — история сообщений;
- `DELETE /conversations/{conversation_id}?user_id=<uuid>` — удалить разговор;
- `GET /search?query=<text>&limit=<n>&excludeId=<uuid>` — поиск.

### WebSocket

- Эндпоинт: `/ws?user_id=<uuid>`;
- запросы JSON-формата:
  - `{"event": "subscribe", "conversation_id": "<id>"}`;
  - `{"event": "new_message", "data": {...}}`;
- В ответ сервер отправляет события с типом `NewMessageEvent` и `ConversationCreateEvent`.

## Конфигурация

Переменные окружения читаются из `.env`.

Обязательные переменные:

```env
DB_NAME=chufal_db
DB_USER=postgres
DB_PASSWORD=secret
DB_HOST=localhost
DB_PORT=5432
```

## Запуск

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Запуск для разработки:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Или быстро:

```powershell
python main.py
```

После старта документация доступна автоматически:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`

## Деплой

Рекомендуемый подход для продакшена:

1. Установить Python и создать виртуальное окружение на сервере.
2. Скопировать код проекта, файл `.env` и зависимости.
3. Установить зависимости из `requirements.txt`.
4. Применить миграции перед запуском:

```powershell
alembic upgrade head
```

5. Запускать приложение через `uvicorn` в режиме продакшена или за reverse proxy:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

6. Оборачивать FastAPI / Uvicorn с помощью process manager:
- `systemd` на Linux;
- `supervisor` или `pm2`;
- любой менеджер, который перезапустит процесс при падении.

7. Внешний веб-сервер / proxy:
- Nginx или Caddy для SSL, статических ресурсов и балансировки;
- прокси `http://127.0.0.1:8000` к внешнему домену.

8. Мониторинг и резервное копирование БД.

> Важно: для продакшена используйте `uvicorn` без `--reload`, с `workers` и обратным прокси. При необходимости добавьте SSL на уровне Nginx.

## Миграции

Alembic настроен на `src/migrations`.

```powershell
alembic revision --autogenerate -m "описание"
alembic upgrade head
```

Если необходимо, используйте `src/migrations/env.py` для дополнительной настройки подключения.

## Структура проекта

```
main.py
requirements.txt
src/
  app/
    api/v1/
    base_models.py
    pydantic_schemas/
    repositories/
    services/
  database/
    engine.py
    session.py
    base.py
  settings.py
src/migrations/
```

## Особенности реализации

- `src/database/engine.py` строит асинхронный SQLAlchemy движок через `asyncpg`;
- `src/database/session.py` предоставляет генератор `get_db()` для зависимостей FastAPI;
- `src/app/api/v1/websocket.py` реализует менеджер подключений и подписок;
- `src/app/services/*` возвращают Pydantic-модели, удобные для JSON-ответов.

## Рекомендации

- Перед запуском проверьте доступность PostgreSQL и корректность `.env`;
- Для нагрузочного тестирования используйте WebSocket-клиент или Postman;
- Если проект в дальнейшем расширяется, рекомендуется добавить JWT/OAuth и полноценную авторизацию.
