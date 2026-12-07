from contextlib import asynccontextmanager

import uvicorn
from api import router as api_router
from core.config import settings
from core.models import db_attach
<<<<<<< HEAD
from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
=======
from core.redis import rd_attach
from fastapi import FastAPI
>>>>>>> external/main


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    yield
    # shutdown
<<<<<<< HEAD
=======
    await rd_attach.dispose()
>>>>>>> external/main
    await db_attach.dispose()


app = FastAPI(
    lifespan=lifespan,
<<<<<<< HEAD
    default_response_class=ORJSONResponse,
=======
>>>>>>> external/main
)
app.include_router(router=api_router)


def func_main():
    uvicorn.run(
        app=settings.host.uvc_app_path,
        host=settings.host.host,
        port=settings.host.port,
        reload=settings.host.uvc_reload,
        workers=settings.host.uvc_workers,
    )


if __name__ == "__main__":
    func_main()
