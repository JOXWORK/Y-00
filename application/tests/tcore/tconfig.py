from secrets import token_hex

from core.config import FastAPITopRouters, settings
from pydantic import BaseModel


def generate_username() -> str:
    return f"test_user_{token_hex(8)}@e.com"


class UserCredentials(BaseModel):
    username: str
    password: str
    is_superuser: bool

    @property
    def register(self) -> dict:
        return {
            "email": self.username,
            "password": self.password,
            "is_active": True,
            "is_superuser": self.is_superuser,
            "is_verified": True,
        }

    @property
    def login(self) -> dict:
        return {
            "username": self.username,
            "password": self.password,
        }


# class URLS(ApiV1Prefix):
#     root: str = "http://app:8000/api/v1"

#     def model_post_init(self, __context):
#         super().model_post_init(__context)

#         for name, body in ApiV1Prefix().model_dump().items():
#             setattr(self, name, lambda endpoint_name, body=body: self.root + body + endpoint_name)

#     def endpoint(self, endpoint_name: str) -> str:
#         return self.root + endpoint_name


class StrPath(str):
    route: str | None = None

    def path(self, endpoint: str) -> str:
        return self.route + endpoint


class TopRoutersModel(FastAPITopRouters):
    root: str

    def model_post_init(self, context):
        routers_dict = self.model_dump()
        routers_dict.pop("root")

        for topname, toprouter in routers_dict.items():
            topprefix = toprouter["prefixes"]["this"]

        return super().model_post_init(context)


class URLMapped(FastAPITopRouters):
    host: str = "app"
    port: int = settings.host.port
    root: str = f"http://app:{port}/"

    exclude: tuple = ("tags", "summary")

    def model_post_init(self, context):
        toprouters = FastAPITopRouters().model_dump()

        print(toprouters, end="\n\n")
        self.raise_from_depth(
            target=toprouters,
            exclude=self.exclude,
            url=self.root,
        )

        return super().model_post_init(context)

    def raise_from_depth(
        self,
        target: dict,
        exclude: tuple,
        url: str,
        *,
        depth=0,
    ) -> dict:
        # print(depth)

        if depth >= 50:
            raise RecursionError("Max recursion depth reached")

        for key, value in {k: v for k, v in target.items() if k not in exclude}.items():
            if isinstance(value, dict):
                self.raise_from_depth(
                    target=value,
                    exclude=exclude,
                    url=url,
                    depth=depth + 1,
                )

            print(depth, ":", key, ":", value)


class TSettings(BaseModel):
    user_credentials: UserCredentials = UserCredentials(
        username=generate_username(),
        password=token_hex(),
        is_superuser=False,
    )

    superuser_credentials: UserCredentials = UserCredentials(
        username=generate_username(),
        password=token_hex(),
        is_superuser=True,
    )

    # urls: URLS = URLS()

    urls: URLMapped = URLMapped()


tsettings = TSettings()
