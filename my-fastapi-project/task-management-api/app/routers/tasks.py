from fastapi import APIRouter, Depends

router =  APIRouter()

@router.get("/api/v1/tasks")
def get_tasks():
    return {"tasks": []}

@router.get("/api/v1/tasks/{task_id}")
def get_taskid(task_id: int):
    return {"taskId": task_id}

def common_dependency():
    return {"message": "Dependency injected successfully"}

@router.get("/api/v1/dependency-test")
def dependency_test(result: dict = Depends(common_dependency)):
    return result

@router.get("/api/v1/tasks")
def get_tasks(config: dict = Depends(common_dependency)):
    return config