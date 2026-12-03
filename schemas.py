"""Pydantic-схемы: что принимаем в запросах и что отдаём в ответах."""

from pydantic import BaseModel, field_validator


def _check_title(value: str | None) -> str:
    if value is None or not value.strip():
        raise ValueError("title не может быть пустым")
    return value.strip()


class TaskCreate(BaseModel):
    """Тело POST /api/tasks."""
    title: str
    description: str | None = None
    completed: bool = False

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        return _check_title(v)


class TaskUpdate(BaseModel):
    """Тело PUT /api/tasks/{id}: все поля необязательные.
    Лишние поля (например, created_at или id) просто игнорируются — изменить их нельзя."""
    title: str | None = None
    description: str | None = None
    completed: bool | None = None

    # валидатор срабатывает, только если поле реально передано в запросе
    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        return _check_title(v)

    @field_validator("completed")
    @classmethod
    def completed_not_null(cls, v):
        if v is None:
            raise ValueError("completed не может быть null")
        return v


class Task(BaseModel):
    """Задача в ответе сервера."""
    id: int
    title: str
    description: str | None
    completed: bool
    created_at: str
