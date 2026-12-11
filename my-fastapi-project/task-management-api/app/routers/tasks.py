from typing import Annotated, TypedDict

from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas.task import TaskCreate

router = APIRouter()


@router.post("/api/v1/tasks", status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate):
    return task


class Task(TypedDict):
    id: int
    title: str
    description: str
    completed: bool


tasks: list[Task] = [
    {
        "id": 101,
        "title": "Complete Module 3",
        "description": "Finish FastAPI capstone",
        "completed": False,
    },
    {
        "id": 102,
        "title": "Learn pytest",
        "description": "Write automated API tests",
        "completed": False,
    },
    {
        "id": 103,
        "title": "Complete FE-4",
        "description": "Finish application setup",
        "completed": True,
    },
]


def get_task_collection() -> list[Task]:
    return tasks


@router.get("/api/v1/tasks")
def get_tasks(task_collection: Annotated[list[Task], Depends(get_task_collection)]):
    return {"tasks": task_collection}


@router.get(
    "/api/v1/tasks/{task_id}", responses={404: {"description": "Task not found"}}
)
def get_task_by_id(
    task_id: int, task_collection: Annotated[list[Task], Depends(get_task_collection)]
):
    for task in task_collection:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@router.get("/api/v1/dependency-test")
def dependency_test(
    task_collection: Annotated[list[Task], Depends(get_task_collection)],
):
    return {
        "message": "Dependency injected successfully",
        "task_count": len(task_collection),
    }
