from dotenv import find_dotenv, load_dotenv
from loguru import logger
from pydantic import SecretStr
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class ConfigYaml(BaseSettings):
    """
    Основной класс конфигурации приложения

    Поддерживается установка полей конфигурации при помощи переменных окружения

    Например, `TG_TOKEN`

    В случае, если требуется переписать вложенные словари, следует их разделять символами `__`

    Например, `VOICE_REPLY__RUN_IMMEDIATELY`
    """

    model_config = SettingsConfigDict(env_nested_delimiter="__")

    tz: str

    app_home: str

    path_secure: bool
    path_prefix: str

    postgres_host: str
    postgres_db: str
    postgres_user: str
    postgres_password: SecretStr

    minio_host: str
    minio_secure: bool
    minio_access_key: str
    minio_secret_key: SecretStr
    minio_bucket: str = "good-deeds"

    keycloak_url: str
    keycloak_realm: str
    keycloak_client: str
    keycloak_secret: SecretStr
    keycloak_verify: bool


def create_config() -> ConfigYaml:
    """
    Создание конфига из переменных окружения
    """

    load_dotenv(find_dotenv())
    full_config = {}

    config_obj = ConfigYaml(**full_config)

    logger.debug(f"\n{config_obj.model_dump_json(indent=4)}")

    return config_obj
