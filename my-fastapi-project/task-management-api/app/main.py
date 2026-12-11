from fastapi import FastAPI

from app.core.config import settings
from app.routers.tasks import router

app = FastAPI(
    title=settings.app_name,
    description="API for managing tasks",
    version="1.0.0",
    debug=settings.debug,
)

app.include_router(router)


@app.get("/health")  # Registers a GET endpoint at /health.
def health_check():
    return {"status": "healthy"}
