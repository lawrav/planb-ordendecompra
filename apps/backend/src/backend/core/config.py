from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Plain Postgres schemes that must be adapted to the async driver.
_PLAIN_POSTGRES_SCHEMES = ("postgres://", "postgresql://")


class DatabaseConfig(BaseModel):
    name: str = Field(default="backend", description="Database name")
    user: str = Field(default="backend", description="Database user")
    password: str = Field(
        default="pa55word", description="Database password"
    )
    host: str = Field(default="localhost", description="Database host")
    port: int = Field(default=5432, description="Database port")
    driver: str = Field(
        default="postgresql+asyncpg", description="SQLAlchemy driver to use"
    )
    echo: bool = Field(default=False, description="Logs SQL queries to the console")
    pool_size: int = Field(
        default=10,
        description="Number of connections to keep open within the pool",
    )
    max_overflow: int = Field(
        default=20, description="Extra connections allowed above pool_size"
    )
    pool_recycle: int = Field(
        default=3600,
        description="Seconds after which the pool recycles a connection",
    )
    pool_pre_ping: bool = Field(
        default=True,
        description="Checks the connection is alive before handing it out from the pool",
    )
    pool_timeout: int = Field(
        default=30,
        description="Seconds to wait before failing to get a connection from the pool",
    )
    isolation_level: Literal[
        "AUTOCOMMIT",
        "READ COMMITTED",
        "READ UNCOMMITTED",
        "REPEATABLE READ",
        "SERIALIZABLE",
    ] = Field(
        default="READ COMMITTED",
        description="Transaction isolation level",
    )
    url_override: str | None = Field(
        default=None,
        description="Full connection URL; if set, host/port/user/password/name are ignored",
    )

    @property
    def url(self) -> str:
        if self.url_override is None:
            return f"{self.driver}://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        # Platforms inject the URL with the plain scheme (postgresql://),
        # but the async engine needs the driver (postgresql+asyncpg://).
        for scheme in _PLAIN_POSTGRES_SCHEMES:
            if self.url_override.startswith(scheme):
                return f"{self.driver}://{self.url_override[len(scheme) :]}"
        return self.url_override


class LoggingConfig(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", description="Logging level (structlog/logging)"
    )


class JWTConfig(BaseModel):
    secret_key: str = Field(
        default="change-me", description="Secret key used to sign JWTs"
    )
    algorithm: str = Field(
        default="HS256", description="Signing algorithm used for JWTs"
    )
    access_token_expire_minutes: int = Field(
        default=30, description="Access token lifetime in minutes"
    )


class AdminBootstrapConfig(BaseModel):
    username: str = Field(
        default="admin", description="Default admin username"
    )
    password_hash: str = Field(
        default="",
        description="Bcrypt hash (not plain text) of the default admin password",
    )


class TemplateConfig(BaseModel):
    """Company data stamped on the official purchase-order PDF."""

    company_name: str = Field(
        default="Plan b) Arrendadora", description="Company name shown on the PDF"
    )
    logo_url: str = Field(
        default="",
        description="Web link of the company logo; downloaded when the PDF is built",
    )
    address: str = Field(
        default=(
            "Av. Moctezuma 3515 Planta baja, Hotel Presidente Local 4E, "
            "Col. Cd. del Sol, CP 45050, Zapopan, Jalisco"
        ),
        description="Company address printed on the PDF footer",
    )
    email: str = Field(
        default="hola@planbarrendadora.com",
        description="Company contact email printed on the PDF footer",
    )


class AppConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.local",
        env_prefix="app_",
        env_nested_delimiter="__",
        extra="ignore",
    )

    name: str = Field(
        default="backend", description="Application name"
    )
    mode: Literal["dev", "prod", "test"] = Field(
        default="dev", description="Application run mode"
    )
    run_migrations_on_startup: bool = Field(
        default=True,
        description="        Applies Alembic migrations (upgrade head) on app startup. "
        "Disable in deployments with multiple concurrent replicas.",
    )
    db: DatabaseConfig = Field(default_factory=DatabaseConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    jwt: JWTConfig = Field(default_factory=JWTConfig)
    admin: AdminBootstrapConfig = Field(default_factory=AdminBootstrapConfig)
    template: TemplateConfig = Field(default_factory=TemplateConfig)
    # Unprefixed on purpose: it is the variable Railway and other platforms inject
    # when attaching a Postgres. It is read here because a nested model only
    # receives variables with its prefix (APP_DB__*).
    database_url: str | None = Field(
        default=None,
        validation_alias="DATABASE_URL",
        description="Full connection URL; takes precedence over APP_DB__*",
    )

    @model_validator(mode="after")
    def _prefer_database_url(self) -> Self:
        if self.database_url is not None:
            self.db = self.db.model_copy(update={"url_override": self.database_url})
        return self


settings = AppConfig()
