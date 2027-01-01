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


class StrU(str):
    route: str | None = None

    def genurl(self, endpoint_name: str) -> str:
        return self.route + endpoint_name


class TopRoutersModel(FastAPITopRouters):
    root: str

    def model_post_init(self, context):
        routers_dict = self.model_dump()
        routers_dict.pop("root")

        for topname, toprouter in routers_dict.items():
            topprefix = toprouter["prefixes"]["this"]

        return super().model_post_init(context)


class MappingRecursionError(RecursionError):
    def __init__(self, max_depth: int = 50, *, message: str = "Maximum dictionary nesting depth of %d exceeded"):
        super().__init__(message % max_depth)


class URLMapped(FastAPITopRouters):
    host: str = "app"
    port: int = settings.host.port
    base: str = f"http://app:{port}"

    exclude: tuple = ("tags", "summary")

    def model_post_init(self, context):
        toprouters = FastAPITopRouters().model_dump()

        for name, router in toprouters.items():
            prefs = self.prune_prefs(router)

            self.map_prefs(
                target=prefs,
                url=self.base,
                mapp=name,
            )

        return super().model_post_init(context)

    def map_prefs(
        self,
        target: dict,
        url: str,
        mapp: str = "",
        *,
        depth: int = 0,
        max_depth: int = 50,
    ) -> str | None:
        if depth > max_depth:
            raise MappingRecursionError(max_depth)

        _url = url
        _target = target
        this_pref = None

        if "this" in _target:
            this_pref = _target["this"]
            _target = {k: v for k, v in _target.items() if k not in ("this", "top_prefix")}

        for key, value in _target.items():
            if isinstance(value, dict):
                if key == "prefixes":
                    _url = _url + self.map_prefs(
                        target=value,
                        url=_url,
                        mapp=mapp + f".{key}",
                        depth=depth + 1,
                    )
                    continue

                self.map_prefs(target=value, url=_url, mapp=mapp + f".{key}")  #! установить стартовую глубину, создать переменную _mapp
                continue

            stru = StrU(value)
            stru.route = _url + this_pref + value

            self.map_attr(attrname=key, value=stru, mapp=mapp)

        if not this_pref:
            return None

        return this_pref

    def map_attr(self, attrname: str, value: StrU, mapp: str) -> None:
        attr = self
        for name in mapp.split("."):
            attr = getattr(attr, name)

        setattr(attr, attrname, value)

    def prune_prefs(
        self,
        target: dict,
        *,
        depth: int = 0,
        max_depth: int = 50,
    ) -> dict:
        if depth > max_depth:
            raise MappingRecursionError(max_depth)

        result = {}

        for key, value in target.items():
            if isinstance(value, dict):
                if key in self.exclude:
                    continue

                if key != "prefixes":
                    value = self.prune_prefs(target=value, depth=depth + 1)

                result[key] = value

        return result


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
