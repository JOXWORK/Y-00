from __future__ import annotations

from typing import TYPE_CHECKING

import orjson
import pytest_asyncio

from tests.tcore.tconfig import tsettings

if TYPE_CHECKING:
    from core.models.user import User
    from httpx import AsyncClient


@pytest_asyncio.fixture(scope="class", loop_scope="class")
async def class_db_auth_header(class_db_user: User, class_httpx_client: AsyncClient):
    response = await class_httpx_client.post(
        url=tsettings.urls.endpoint("/auth/login"),
        data=tsettings.user_credentials.login,
    )

    assert response.status_code == 200

    data = orjson.loads(response.text)
    access_token = data["access_token"]

    return {"Authorization": f"Bearer {access_token}"}
