"""devops-api: a small FastAPI microservice."""

import time
from itertools import count
from threading import Lock

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app import dashboard
from app.config import START_TIME, get_settings

app = FastAPI(title="devops-api", description="Small microservice for the DevOps final project")


class TaskIn(BaseModel):
    title: str


class Task(BaseModel):
    id: int
    title: str
    done: bool = False


# In-memory storage: each replica has its own list, and it resets on restart.
_tasks: list[Task] = []
_ids = count(1)
_lock = Lock()


def build_info() -> dict:
    s = get_settings()
    return {
        "app": s.app_name,
        "version": s.app_version,
        "platform": s.platform,
        "hostname": s.hostname,
        "uptime_seconds": round(time.time() - START_TIME, 1),
    }


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index() -> str:
    return dashboard.render(build_info(), color=get_settings().app_color)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/info")
def info() -> dict:
    return build_info()


@app.get("/api/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    return _tasks


@app.post("/api/tasks", response_model=Task, status_code=201)
def create_task(payload: TaskIn) -> Task:
    with _lock:
        task = Task(id=next(_ids), title=payload.title)
        _tasks.append(task)
    return task
