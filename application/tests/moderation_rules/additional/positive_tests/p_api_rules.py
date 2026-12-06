from __future__ import annotations

from typing import TYPE_CHECKING

from tests.testing_core.schemas.rules import RulesValidationSchema
from tests.testing_core.unit_helpers.validation.task_response import task_response_validate

if TYPE_CHECKING:
    from httpx import AsyncClient

    from application.tests.testing_core.schemas.rules import RulesModel


class PositiveAPIRulesTest:
    async def test_update_rules(
        self,
        class_db_auth_header: dict,
        class_httpx_client: AsyncClient,
        rules_model: RulesModel,
        url_rules,
        class_prepare_db_delete_rules_if_exists,
    ):
        for rule_dict in (
            rules_model.rules,
            rules_model.rules2,
        ):
            response = await class_httpx_client.post(
                url=url_rules.create,
                headers=class_db_auth_header,
                json={"rules": rule_dict},
            )

            assert response.status_code == 200

            await task_response_validate(
                class_db_auth_header,
                class_httpx_client,
                response_content=response.content,
                validation_model=None,
            )

            response = await class_httpx_client.post(
                url=url_rules.get,
                headers=class_db_auth_header,
            )

            assert response.status_code == 200

            result = await task_response_validate(
                class_db_auth_header,
                class_httpx_client,
                response_content=response.content,
                validation_model=RulesValidationSchema,
            )

            assert result.rules == rule_dict
