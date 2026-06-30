from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from loguru import logger
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_403_FORBIDDEN

from src.ui.provider import provider
from src.ui.routers import (
    admin,
    deeds,
    login,
    minio,
)

description = """
UI сервис для управления ботами в коробках
"""

tags_metadata = [
    {
        "name": "good-deed",
        "description": "Регистрация хороших дел",
    },
    {
        "name": "admin",
        "description": "Просмотр зарегистрированных хороших дел",
    },
    {
        "name": "login",
        "description": " Авторизация в приложении в приложение",
    },
    {
        "name": "healthz",
        "description": "Проверка того что приложение живо",
    },
    {
        "name": "minio",
        "description": "Прокси для получения изображений из MinIO",
    },
]


@asynccontextmanager
async def lifespan(_: FastAPI):  # noqa: ANN201
    """
    Асинхронная инциализация провайдера при старте приложения
    """
    await provider.async_init()
    yield


app = FastAPI(
    title="Хорошие дела",
    description=description,
    openapi_tags=tags_metadata,
    version="0.0.1",
    redoc_url=f"{provider.config.path_prefix}/redoc",
    docs_url=f"{provider.config.path_prefix}/docs",
    openapi_url=f"{provider.config.path_prefix}/openapi.json",
    lifespan=lifespan,
)


@app.exception_handler(HTTPException)
async def handle_httpexception(request: Request, e: HTTPException) -> JSONResponse | RedirectResponse:
    """
    Перенаправляет неавторизованного пользователя на страницу авторизации в случае ошибки 401

    Возвращает ошибку во всех остальных слачаях
    """
    if e.status_code == HTTP_401_UNAUTHORIZED:
        return login.refresh_token(request) or await login.redirect_to_login(request)
    if e.status_code == HTTP_403_FORBIDDEN:
        return RedirectResponse(provider.config.path_prefix + "/logout")
    logger.warning(str(e))
    return JSONResponse({"error": True, "detail": e.detail}, status_code=e.status_code)


@app.exception_handler(Exception)
async def handle_exception(_: Request, e: Exception) -> JSONResponse | RedirectResponse:
    """
    Возвращает ошибку запроса
    """
    logger.warning(str(e))
    return JSONResponse({"error": True}, status_code=500)


app.mount(
    f"{provider.config.path_prefix}/assets",
    StaticFiles(directory=f"{provider.config.app_home}/src/ui/assets"),
    name="assets",
)


@app.get(f"{provider.config.path_prefix}/healthz", tags=["healthz"])
async def healthz() -> PlainTextResponse:
    """
    Возвращает состояние сервера
    """
    return PlainTextResponse("OK")


@app.get("/")
async def root() -> RedirectResponse:
    return RedirectResponse(provider.config.path_prefix + "/good-deed")


app.include_router(login.router)
app.include_router(minio.router)

app.include_router(deeds.router)
app.include_router(admin.router)
