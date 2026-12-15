import logging
from pathlib import Path

from pydantic import BaseModel, Field, PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).parent.parent


class HostSettings(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000

    uvc_reload: bool
    uvc_app_path: str = "main:app"
    uvc_workers: int


class ApiMainRouterSettings(BaseModel):
    prefix: str = "/api"


class ApiV1Prefix(BaseModel):
    router_v1: str = "/v1"
    auth: str = "/auth"
    auth_test: str = "/auth-test"
    task_response: str = "/task-response"
    service: str = "/service"

    @property
    def bearer_transport(self):
        # api/v1/auth/login

        return "".join(
            [
                ApiMainRouterSettings().prefix.replace("/", ""),
                self.router_v1,
                self.auth,
                "/login",
            ]
        )


class ApiV1Tags(BaseModel):
    auth: list[str] = ["Auth"]
    auth_test: list[str] = ["Auth test"]

    task_response: list[str] = ["Task response"]

    service: list[str] = ["Service"]


class ApiV1Summary(BaseModel):
    pass


class ApiV1Subs(BaseModel):
    prefix: ApiV1Prefix = ApiV1Prefix()
    tags: ApiV1Tags = ApiV1Tags()
    summary: ApiV1Summary = ApiV1Summary()


class ApiCustoms(BaseModel):
    v1: ApiV1Subs = ApiV1Subs()
    main_router: ApiMainRouterSettings = ApiMainRouterSettings()


class APIV1Prefixes(BaseModel):
    this: str = "/v1"
    auth: str = "/auth"
    auth_test: str = "/auth-test"
    task_response: str = "/task-response"
    service: str = "/service"

    top_prefix: str | None = None

    @property
    def bearer_transport(self):
        # api/v1/auth/login

        return "".join(
            [
                self.top_prefix.replace("/", ""),
                self.this,
                self.auth,
                "/login",
            ]
        )

    @bearer_transport.setter
    def bearer_transport(self, value: str):
        self.top_prefix = value


class APIV1Tags(BaseModel):
    auth: list[str] = ["Auth"]
    auth_test: list[str] = ["Auth test"]
    task_response: list[str] = ["Task response"]
    service: list[str] = ["Service"]


class APIV1Summary(BaseModel):
    pass


class APIV1Router(BaseModel):
    prefixes: APIV1Prefixes = APIV1Prefixes()
    tags: APIV1Tags = APIV1Tags()
    summary: APIV1Summary = APIV1Summary()


class APIRestPrefixes(BaseModel):
    this: str = "/api"


class APIRestRouter(BaseModel):
    prefixes: APIRestPrefixes = APIRestPrefixes()

    v1: APIV1Router = APIV1Router()
    v1.prefixes.bearer_transport = prefixes.this


class FastAPITopRouters(BaseModel):
    api: APIRestRouter = APIRestRouter()


class DBSettings(BaseModel):
    url: PostgresDsn
    echo: bool
    echo_pool: bool = False
    pool_size: int = 50
    max_overflow: int = 20
    naming_convention: dict[str, str] = {
        "ix": "ix_%(table_name)s__%(column_0_N_name)s",
        "uq": "uq_%(table_name)s__%(column_0_N_name)s",
        "ck": "ck_%(table_name)s__%(constraint_name)s",
        "fk": "fk_%(table_name)s__%(column_0_N_name)s__%(referred_table_name)s__%(referred_column_0_N_name)s",
        "pk": "pk_%(table_name)s__%(column_0_N_name)s",
    }


class RedisConfig(BaseModel):
    url: str


class RedisDBSettings(BaseModel):
    username: str
    password: str
    rate_limit: RedisConfig
    taskiq: RedisConfig
    llm_response_journal: RedisConfig

    def get_auth_credentials(self) -> dict:
        return {
            "username": self.username,
            "password": self.password,
        }


class TaskiqBroker(BaseModel):
    maxlen: int = 10_000
    approximate: bool = True


class TaskiqResultBackend(BaseModel):
    result_ex_time: int = 3600  # sec


class TaskiqSettings(BaseModel):
    broker: TaskiqBroker = TaskiqBroker()
    result_backend: TaskiqResultBackend = TaskiqResultBackend()


class AccessToken(BaseModel):
    lifetime_seconds: int = 3600

    reset_password_token_secret: str
    verification_token_secret: str


class UserSession(BaseModel):
    lifetime_minutes: float = 0
    lifetime_hours: float = 0
    lifetime_days: float = 7
    reissue_max_amount: int = 51  # strict: x == reissue_max_amount -> error


class RefreshToken(BaseModel):
    hmac_secret: str


class AuthSettings(BaseModel):
    access_token: AccessToken
    refresh_token: RefreshToken
    user_session: UserSession = UserSession()


class OAuth2PasswordBearerSchemeSettings(BaseModel):
    auto_error: bool = False


class HTTPBearerSchemeSettings(BaseModel):
    auto_error: bool = False


class RateLimitEndpoint(BaseModel):
    limit: int
    timeout_sec: int  # seconds


class RateLimitSettings(BaseModel):
    hmac_secret: str

    rate_limit: RateLimitEndpoint = RateLimitEndpoint(
        limit=3,
        timeout_sec=3600,
    )

    user_email_rate_limit: RateLimitEndpoint = RateLimitEndpoint(
        limit=1,
        timeout_sec=600,
    )

    pydantic_schema_rate_limit: RateLimitEndpoint = RateLimitEndpoint(
        limit=4,
        timeout_sec=10,
    )

    request_verify_token: RateLimitEndpoint = RateLimitEndpoint(
        limit=1,
        timeout_sec=600,
    )

    forgot_password: RateLimitEndpoint = RateLimitEndpoint(
        limit=1,
        timeout_sec=600,
    )

    fastapi_users__register: RateLimitEndpoint = RateLimitEndpoint(
        limit=2,
        timeout_sec=60,
    )

    task_response: RateLimitEndpoint = RateLimitEndpoint(
        limit=20,
        timeout_sec=5,
    )


class CloudRuAPISettings(BaseModel):
    model: str = "deepseek-ai/DeepSeek-V4-Pro"
    url: str
    key: SecretStr


class LLMResponseJournalSettings(BaseModel):
    lifetime_days: int = 3
    lifetime_hours: int = 0


class TaskLoggerSettings(BaseModel):
    name: str = "task_logger"
    level: int = logging.INFO


class Settings(BaseSettings):
    ROOT_DIR: Path = ROOT_DIR

    model_config = SettingsConfigDict(
        env_file=None,
        env_file_encoding="UTF-8",
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APPLICATION__",
    )

    api: ApiCustoms = ApiCustoms()

    routers: FastAPITopRouters = FastAPITopRouters()

    host: HostSettings

    db: DBSettings

    redis: RedisDBSettings

    taskiq: TaskiqSettings = TaskiqSettings()

    auth: AuthSettings

    rate_limit: RateLimitSettings

    cloud_ru_api: CloudRuAPISettings

    llm_response_journal: LLMResponseJournalSettings = LLMResponseJournalSettings()

    task_logger: TaskLoggerSettings = TaskLoggerSettings()


## Допустимо передовать в env_file кортеж из нескольких .env файлов, перегружающих друг друга и значения конфига.
## Например, env_file=(".env", ".env.template"). В .env указывается secrets информация, перегружая информацию из .env.template.
## Такой подход удобен для загрузки файлов конфига в репозиторий, не раскрывая secrets информацию.

settings = Settings()
