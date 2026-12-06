from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

# from negative_tests.common import NegativeCommon
from additional.negative_tests.n_common import NegativeCommon
from additional.positive_tests.p_common import PositiveCommon
from tests.testing_core.schemas.rules import RulesValidationSchema
from tests.testing_core.unit_helpers.validation.task_response import task_response_validate

if TYPE_CHECKING:
    from core.models.user import User
    from httpx import AsyncClient
    from tests.testing_core.schemas.rules import RulesModel


@pytest.mark.asyncio(loop_scope="class")
class TestModerationRules(NegativeCommon, PositiveCommon):
    async def test_create_rules(
        self,
        class_db_auth_header: dict,
        class_httpx_client: AsyncClient,
        rules_model: RulesModel,
        url_rules,
        class_db_user: User,
        class_rules_db_presence_check_with_delete,
    ):
        response = await class_httpx_client.post(
            url=url_rules.create,
            headers=class_db_auth_header,
            json={"rules": rules_model.rules},
        )

        assert response.status_code == 200

        await task_response_validate(
            class_db_auth_header,
            class_httpx_client,
            response_content=response.content,
            validation_model=None,
        )

    async def test_get_rules(
        self,
        class_db_auth_header: dict,
        class_httpx_client: AsyncClient,
        url_rules,
        class_db_rules,
        class_rules_db_presence_check_with_delete,
    ):
        response = await class_httpx_client.post(
            url=url_rules.get,
            headers=class_db_auth_header,
        )

        assert response.status_code == 200

        await task_response_validate(
            class_db_auth_header,
            class_httpx_client,
            response_content=response.content,
            validation_model=RulesValidationSchema,
        )

    async def test_delete_rules(
        self,
        class_db_auth_header: dict,
        class_httpx_client: AsyncClient,
        url_rules,
        class_db_rules,
        class_rules_db_absence_check,
    ):
        response = await class_httpx_client.delete(
            url=url_rules.delete,
            headers=class_db_auth_header,
        )

        assert response.status_code == 200

        await task_response_validate(
            class_db_auth_header,
            class_httpx_client,
            response_content=response.content,
            validation_model=None,
        )
