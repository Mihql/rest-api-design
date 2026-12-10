from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

router =  APIRouter()

tasks = [{
    "id": 101,
    "title": "Complete Module 3",
    "description": "Finish FastApi capstone",
    "completed": False
}]

@router.get("/api/v1/tasks")
def get_tasks():
    return {"tasks": tasks}

@router.get(
        "/api/v1/tasks/{task_id}",
        responses={404: {"description": "Task not found"}}
)
def get_task_by_id(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return {"task": task}
    raise HTTPException(
        status_code=404,
        detail="Task not found"   
    )

def common_dependency():
    return {"message": "Dependency injected successfully"}

@router.get("/api/v1/dependency-test")
def dependency_test(
    result: Annotated[dict, Depends(common_dependency)]):
    return result