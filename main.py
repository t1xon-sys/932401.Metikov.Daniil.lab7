"""Лабораторная работа №7. CRUD для задач: FastAPI + SQLite (вариант 1)."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

import database as db
from schemas import Task, TaskCreate, TaskUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()  # при старте сервера создаём таблицу, если её нет
    yield


app = FastAPI(title="Lab 7 — Tasks API", lifespan=lifespan)


# FastAPI по умолчанию отвечает 422 на ошибки валидации.
# По заданию: пустой title → 400, неверный ID → 404.
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()

    # id в URL не число (например, /api/tasks/abc) — такой задачи точно нет
    if any(err["loc"][0] == "path" for err in errors):
        return JSONResponse(status_code=404, content={"detail": "Задача не найдена"})

    messages = []
    for err in errors:
        field = ".".join(str(p) for p in err["loc"][1:]) or "body"
        msg = err["msg"].removeprefix("Value error, ")
        messages.append(f"{field}: {msg}")
    return JSONResponse(status_code=400, content={"detail": "; ".join(messages)})


def _not_found(task_id: int) -> HTTPException:
    return HTTPException(status_code=404, detail=f"Задача с id={task_id} не найдена")


@app.get("/api/tasks", response_model=list[Task])
def list_tasks():
    """Все задачи, отсортированные по created_at DESC."""
    return db.get_all_tasks()


@app.get("/api/tasks/{task_id}", response_model=Task)
def read_task(task_id: int):
    task = db.get_task(task_id)
    if task is None:
        raise _not_found(task_id)
    return task


@app.post("/api/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate):
    return db.create_task(payload.title, payload.description, payload.completed)


@app.put("/api/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, payload: TaskUpdate):
    # exclude_unset=True — берём только те поля, что пришли в запросе
    task = db.update_task(task_id, payload.model_dump(exclude_unset=True))
    if task is None:
        raise _not_found(task_id)
    return task


@app.delete("/api/tasks/{task_id}", response_model=Task)
def delete_task(task_id: int):
    task = db.delete_task(task_id)
    if task is None:
        raise _not_found(task_id)
    return task


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
