from typing import Annotated

import sqlalchemy as sa
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from src.ui.app import provider
from src.ui.dependencies import RequireRoles, get_user
from src.ui.helpers import template
from src.ui.keycloak import KEYCLOAK_ROLE, KeycloakUser
from src.utils.db_model import GoodDeed

router = APIRouter(prefix=provider.config.path_prefix, dependencies=[Depends(RequireRoles([KEYCLOAK_ROLE]))])


@router.get("/admin", tags=["admin"])
async def get_all_good_deeds(request: Request, user: Annotated[KeycloakUser, Depends(get_user)]) -> HTMLResponse:
    """Показывает форму для регистрации хорошего дела"""
    async with provider.db_sessionmaker() as db_session:
        good_deeds = await db_session.scalars(sa.select(GoodDeed))
    return template(
        request=request,
        user=user,
        template_name="admin.j2.html",
        title="Администрирование",
        minio_bucket=provider.config.minio_bucket,
        good_deeds=good_deeds,
    )
