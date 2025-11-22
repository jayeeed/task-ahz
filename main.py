from fastapi import FastAPI
import uvicorn
from app.routes import router as api_router
from app.bg_tasks import celery_app
from app import bg_tasks

app = FastAPI(title="Library Management", version="1.0.0")

app.include_router(api_router, prefix="/api")

celery_app.conf.timezone = "UTC"
celery_app.conf.beat_schedule = {
    "archive-old-books": {
        "task": "app.bg_tasks.archive_old_books",
        "schedule": 60.0,
    },
}


@app.get("/")
async def root():
    return {"message": "hello world"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
