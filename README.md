# Chufal — бэкенд для мессенджер-приложения

**Обзор**
- Backend: `FastAPI` приложение. Точка входа приложения — `main.py`.
- Архитектура: слоёная — модели SQLAlchemy (`src/app/base_models.py`), репозитории (`src/app/repositories`), сервисы (`src/app/services`), HTTP/WebSocket роуты (`src/app/api/v1`).

**Технологии и зависимости**
- Python 3.10+
- FastAPI, Uvicorn
- SQLAlchemy (async) + `asyncpg` (Postgres)
- Alembic для миграций
- Pydantic / pydantic_settings для валидации и загрузки `.env`
- Список зависимостей: `requirements.txt`.

**Компоненты и логика**
- Модели базы данных: `src/app/base_models.py` — определены таблицы `users`, `conversations`, `messages`, `groups`, `conversation_participants`, `group_members`.
- Слой репозиториев: `src/app/repositories/*` — низкоуровневые операции с БД (запросы SELECT/INSERT/DELETE), принимает `AsyncSession` и модель/таблицу.
- Слой сервисов: `src/app/services/*` — бизнес-логика: преобразование DTO (pydantic) в сущности, вызовы репозиториев, возврат pydantic-ответов.
- API-слой: `src/app/api/v1/*` — роуты HTTP (`auth`, `users`, `messages`, `conversations`, `search`) и WebSocket (`websocket.py`). Роуты создают репозитории и сервисы с `AsyncSession` от `src/database/session.get_db`.
- WebSocket: `src/app/api/v1/websocket.py` — `ConnectionManager` управляет подключениями, подписками на разговоры и широковещательной отправкой новых сообщений. Клиент шлёт события `subscribe`/`new_message`.

**Поток данных — пример нового сообщения**
1. Клиент WebSocket отправляет `event: "new_message"` с данными сообщения.
2. Веб-сокет-эндпоинт валидирует DTO через pydantic (`MessageCreate`).
3. `MessageService` вызывает `MessageRepository.add` — сохраняет запись в `messages`.
4. После успешной записи сервер рассылает `NewMessageEvent` всем подписанным на разговор клиентам.

**Переменные окружения**
- Файл: `.env` в корне проекта (читается `src/settings.py`). Обязательные переменные:
	- `DB_NAME`
	- `DB_USER`
	- `DB_PASSWORD`
	- `DB_HOST`
	- `DB_PORT`

Пример `.env`:

```
DB_NAME=chufal_db
DB_USER=postgres
DB_PASSWORD=secret
DB_HOST=localhost
DB_PORT=5432
```

**Миграции**
- Alembic использует `script_location = %(here)s/src/migrations` (см. `alembic.ini`).
- Команды:

```powershell
alembic revision --autogenerate -m "описание"
alembic upgrade head
```

Если alembic не получает URL из окружения, настройте `env.py` или задайте `sqlalchemy.url` в `alembic.ini`.

**Локальная подготовка и запуск (Windows)**
1. Создать виртуальное окружение и активировать:

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
```

2. Установить зависимости:

```powershell
pip install -r requirements.txt
```

3. Подготовить `.env` с параметрами БД (см. выше).

4. Применить миграции (если требуется):

```powershell
alembic upgrade head
```

5. Запустить сервер (варианты):

```powershell
# Вариант A — быстрый: запускает main.py (host в файле: 192.168.0.8)
python main.py

# Вариант B — рекомендуемый для разработки:
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Полезные команды**
- Установить новые зависимости и обновить `requirements.txt`:

```powershell
pip install <package>
pip freeze > requirements.txt
```

- Проверить доступность БД (пример, psql / pgcli)
- Запустить alembic с конкретным URL: `alembic -x db_url="postgresql+asyncpg://..." upgrade head` (если настроено в `env.py`).
