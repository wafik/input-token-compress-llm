from fastapi import FastAPI

from app.config import settings
from app.routes import chat, health, compression


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_title)
    app.include_router(health.router)
    app.include_router(compression.router)
    app.include_router(chat.router)
    return app


app = create_app()
