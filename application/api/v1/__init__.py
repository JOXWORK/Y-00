# ruff: noqa: F401, I001

from core.config import settings
from fastapi import APIRouter

from .authentication.authentication import router as authentication_router
from .authentication.reissue import router as reissue_router
from .authentication_test.views import router as authentication_test_router
from .task_response.views import router as task_response_router
from .healthcheck.views import router as healthcheck_router

router = APIRouter(prefix=settings.routers.api.v1.prefixes.this)


router.include_router(
    router=authentication_router,
    tags=settings.routers.api.v1.tags.auth,
)

router.include_router(
    router=reissue_router,
    tags=settings.routers.api.v1.tags.auth,
    prefix=settings.routers.api.v1.prefixes.auth,
)


router.include_router(
    router=authentication_test_router,
    tags=settings.routers.api.v1.tags.auth_test,
    prefix=settings.routers.api.v1.prefixes.auth_test,
)

router.include_router(
    router=task_response_router,
    tags=settings.routers.api.v1.tags.task_response,
    prefix=settings.routers.api.v1.prefixes.task_response,
)

router.include_router(
    router=healthcheck_router,
    tags=settings.routers.api.v1.tags.service,
    prefix=settings.routers.api.v1.prefixes.service,
)
