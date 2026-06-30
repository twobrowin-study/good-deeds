from fastapi import Request
from fastapi.security import OAuth2AuthorizationCodeBearer
from loguru import logger

from src.ui.keycloak import Keycloak
from src.utils.bb_provider import BBProvider
from src.utils.db_model import Base


class OAuth2AuthorizationCodeBearerOrCookie(OAuth2AuthorizationCodeBearer):
    """Расширение стандартной зависимости OAuth2AuthorizationCodeBearer
    При наличии куки Authorization и отсутствии хедера Authorization,
    берет токен из куки.
    """

    async def __call__(self, request: Request) -> str | None:
        authorization_header = request.headers.get("Authorization")
        authorization_cookie = request.cookies.get("Authorization")

        if not authorization_header and authorization_cookie:
            logger.debug("No Authorization header, but cookie found - using Authorization cookie as Bearer token")
            return authorization_cookie

        logger.debug("Using default OAuth2AuthorizationCodeBearer behavior")
        return await super().__call__(request)


class Provider(BBProvider):
    """
    Класс, обеспечивающий работу приложения UI
    """

    def __init__(self) -> None:
        super().__init__()

        self.keycloak = Keycloak(
            server_url=self.config.keycloak_url,
            realm_name=self.config.keycloak_realm,
            client_id=self.config.keycloak_client,
            client_secret_key=self.config.keycloak_secret.get_secret_value(),
            verify=self.config.keycloak_verify,
        )

        self.oauth2_scheme = OAuth2AuthorizationCodeBearerOrCookie(
            authorizationUrl=f"{self.config.keycloak_url}/relams/{self.config.keycloak_realm}/protocol/openid-connect/auth",
            tokenUrl=f"{self.config.keycloak_url}/relams/{self.config.keycloak_realm}/protocol/openid-connect/token",
        )

    async def async_init(self) -> None:
        """
        Асинхронная инциализация
        """
        logger.info("Async initializing...")

        logger.info("Initializing DB...")
        async with self.db_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        logger.info(f"Initializing MinIO bucket {self.config.minio_bucket}")
        await self.minio.create_bucket(self.config.minio_bucket)

        logger.info("Done async initialize...")


provider = Provider()
