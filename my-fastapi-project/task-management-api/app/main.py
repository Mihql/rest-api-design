from fastapi import FastAPI

from app.routers.tasks import router

app = FastAPI(
    title="Task Management API",
    description="API for managing tasks",
    version="1.0.0"
)

app.include_router(router)

@app.get("/health") # Registers a GET endpoint at /health.
def health_check():
    return {"status": "healthy"}