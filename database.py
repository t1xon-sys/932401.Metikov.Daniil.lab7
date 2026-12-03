"""Работа с базой данных SQLite: создание таблицы и CRUD-функции для задач."""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

# Путь к файлу БД (можно переопределить переменной окружения TASKS_DB, например для тестов)
DB_PATH = os.environ.get("TASKS_DB", str(Path(__file__).with_name("tasks.db")))

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER  PRIMARY KEY,
    title       TEXT     NOT NULL,
    description TEXT,
    completed   BOOLEAN  DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
)
"""

# Поля, которые разрешено менять через PUT (created_at и id менять нельзя)
UPDATABLE_FIELDS = ("title", "description", "completed")


@contextmanager
def get_connection():
    """Открывает соединение, коммитит при успехе, откатывает при ошибке, всегда закрывает."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # строки можно читать как словари
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Создаёт таблицу tasks, если её ещё нет."""
    with get_connection() as conn:
        conn.execute(CREATE_TABLE_SQL)


def _row_to_dict(row: sqlite3.Row) -> dict:
    """SQLite хранит BOOLEAN как 0/1 — переводим в True/False."""
    task = dict(row)
    task["completed"] = bool(task["completed"])
    return task


# ---------- CREATE ----------
def create_task(title: str, description: str | None = None, completed: bool = False) -> dict:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, description, completed) VALUES (?, ?, ?)",
            (title, description, int(completed)),
        )
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (cur.lastrowid,)).fetchone()
    return _row_to_dict(row)


# ---------- READ ----------
def get_all_tasks() -> list[dict]:
    """Все задачи, сначала новые (created_at DESC; при равном времени — по id)."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY created_at DESC, id DESC").fetchall()
    return [_row_to_dict(r) for r in rows]


def get_task(task_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return _row_to_dict(row) if row else None


# ---------- UPDATE ----------
def update_task(task_id: int, fields: dict) -> dict | None:
    """Обновляет только title / description / completed. Возвращает None, если задачи нет."""
    fields = {k: v for k, v in fields.items() if k in UPDATABLE_FIELDS}

    with get_connection() as conn:
        if conn.execute("SELECT 1 FROM tasks WHERE id = ?", (task_id,)).fetchone() is None:
            return None

        if fields:
            # имена столбцов берутся только из белого списка UPDATABLE_FIELDS, значения — через "?"
            set_clause = ", ".join(f"{name} = ?" for name in fields)
            values = [int(v) if name == "completed" else v for name, v in fields.items()]
            conn.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", (*values, task_id))

        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return _row_to_dict(row)


# ---------- DELETE ----------
def delete_task(task_id: int) -> dict | None:
    """Удаляет задачу и возвращает её (или None, если такой нет)."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            return None
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return _row_to_dict(row)
