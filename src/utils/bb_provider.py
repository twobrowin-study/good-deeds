from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.utils.config_model import create_config
from src.utils.minio_client import MinIOClient


class BBProvider:
    """
    Класс, обеспечивающий работу бота в коробке
    """

    def __init__(self) -> None:
        self.config = create_config()
        self.db_engine = create_async_engine(
            f"postgresql+asyncpg://{self.config.postgres_user}:{self.config.postgres_password.get_secret_value()}@{self.config.postgres_host}/{self.config.postgres_db}",
            echo=False,
            pool_size=10,
            max_overflow=2,
            pool_recycle=300,
            pool_pre_ping=True,
            pool_use_lifo=True,
        )
        self.db_sessionmaker = async_sessionmaker(bind=self.db_engine)
        self.minio = MinIOClient(
            self.config.minio_host,
            self.config.minio_secure,
            self.config.minio_access_key,
            self.config.minio_secret_key.get_secret_value(),
        )
        self.tz = ZoneInfo(self.config.tz)
