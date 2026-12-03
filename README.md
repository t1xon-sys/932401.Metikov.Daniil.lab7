# Лабораторная работа №7. Работа с БД (SQLite) и CRUD-операции

**Студент:** Метиков Даниил, гр. 932401
**Вариант 1:** «Задачи». Сделано на **FastAPI** вместо Express.

## Структура

```
database.py     — SQLite: создание таблицы tasks + CRUD-функции
schemas.py      — Pydantic-схемы (валидация входных данных, формат ответа)
main.py         — FastAPI-приложение и маршруты /api/tasks
test_api.py     — автотесты (pytest)
requirements.txt
```

Файл БД `tasks.db` создаётся сам при первом запуске.

## Таблица

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER  PRIMARY KEY,
    title       TEXT     NOT NULL,
    description TEXT,
    completed   BOOLEAN  DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Запуск

```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
uvicorn main:app --reload      # или: python main.py
```

- API: http://127.0.0.1:8000/api/tasks
- Swagger UI (там можно проверить все запросы): http://127.0.0.1:8000/docs

Тесты: `pytest -v`

## Маршруты

| Метод  | URL               | Что делает                              | Коды          |
|--------|-------------------|-----------------------------------------|---------------|
| GET    | /api/tasks        | все задачи, сортировка created_at DESC  | 200           |
| GET    | /api/tasks/{id}   | одна задача (доп.)                      | 200, 404      |
| POST   | /api/tasks        | создать задачу                          | 201, 400      |
| PUT    | /api/tasks/{id}   | изменить title / description / completed | 200, 400, 404 |
| DELETE | /api/tasks/{id}   | удалить задачу (возвращает удалённую)   | 200, 404      |

- Пустой или отсутствующий `title` → **400**.
- Несуществующий или нечисловой `id` → **404**.
- В PUT можно передать только часть полей; `created_at` и `id` игнорируются и не меняются.

## Примеры (curl)

```bash
curl -X POST http://127.0.0.1:8000/api/tasks -H "Content-Type: application/json" -d "{\"title\":\"Сдать лабу\",\"description\":\"до пятницы\"}"
curl http://127.0.0.1:8000/api/tasks
curl -X PUT http://127.0.0.1:8000/api/tasks/1 -H "Content-Type: application/json" -d "{\"completed\":true}"
curl -X DELETE http://127.0.0.1:8000/api/tasks/1
```
