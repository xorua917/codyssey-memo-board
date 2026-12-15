"""Uvicorn entry point and application lifespan."""
from contextlib import asynccontextmanager
from os import environ
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from app.database import Database
from app.routers.memos import router
from app.services.memos import MemoNotFound
from app.views import PROJECT, render


def create_app(database_path: Path | None = None) -> FastAPI:
    if database_path is None:
        database_path = Path(environ.get("MEMO_BOARD_DB", str(PROJECT / "database.db")))
    database = Database(database_path.resolve())

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        database.initialize()
        try:
            yield
        finally:
            database.engine.dispose()

    app = FastAPI(title="메모 보관함", lifespan=lifespan)
    app.state.database = database
    app.mount("/static", StaticFiles(directory=PROJECT / "static"), name="static")
    app.include_router(router)

    @app.exception_handler(MemoNotFound)
    async def memo_not_found(request: Request, error: MemoNotFound) -> Response:
        return render(request, "memo_missing.html", page="missing", status_code=404)

    return app


app = create_app()
