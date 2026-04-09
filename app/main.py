from __future__ import annotations

from fastapi import FastAPI

from app.routes.delete import router as delete_router
from app.routes.get import router as get_router
from app.routes.post import router as post_router
from app.routes.recommend import router as recommend_router


def create_app() -> FastAPI:
    app = FastAPI(title="구독 목록/추천 서버")

    app.include_router(get_router)
    app.include_router(post_router)
    app.include_router(delete_router)
    app.include_router(recommend_router)

    return app


app = create_app()

