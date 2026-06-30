from io import BytesIO
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from loguru import logger
from PIL import Image

from src.ui.app import provider
from src.ui.helpers import template
from src.utils.db_model import GoodDeed

router = APIRouter(prefix=provider.config.path_prefix)


@router.get("/good-deed", tags=["good-deed"])
async def form_good_deed(request: Request, *, created: bool = False, error: bool = False) -> HTMLResponse:
    """Показывает форму для регистрации хорошего дела"""
    return template(
        request=request,
        user=None,
        created=created,
        error=error,
        template_name="good_deed.j2.html",
        title="Добавить хорошее дело",
    )


@router.post("/good-deed", tags=["good-deed"])
async def post_good_deed(
    name: Annotated[str, Form(...)],
    deed: Annotated[str, Form(...)],
    photo: UploadFile,
    request: Request,
) -> HTMLResponse:
    """Регистрирует хорошее дела"""
    photo_uuid = str(uuid4())
    logger.info(f"Got new good deeed: {name}, {deed}, photo uid {photo_uuid}")

    assert photo.content_type

    image_format = photo.content_type.removeprefix("image/").upper()

    photo.file.seek(0)
    with Image.open(photo.file, formats=[image_format]) as image:
        image.thumbnail((256, 256))

        thumbnail_bio = BytesIO()
        image.save(thumbnail_bio, format=image_format)

        await provider.minio.put_object(
            provider.config.minio_bucket,
            photo_uuid,
            thumbnail_bio,
            thumbnail_bio.getbuffer().nbytes,
            content_type=photo.content_type,
        )

    async with provider.db_sessionmaker() as db_session:
        db_session.add(GoodDeed(name=name, deed=deed, photo=photo_uuid))
        await db_session.commit()

    return await form_good_deed(request, created=True, error=False)
