from __future__ import annotations

from typing import TYPE_CHECKING

from core.taskiq.task_messages import TaskResponseMessages
from tests.testing_core.schemas.task_message import TaskMessageSchema
from tests.testing_core.unit_helpers.validation.task_response import task_response_validate

if TYPE_CHECKING:
    from httpx import AsyncClient
    from tests.testing_core.schemas.rules import RulesModel

#! добавить проверки наличия/отсутсвтия записей правил в бд


class NegativeAPIRulesTest:
    async def test_create_rules_with_wrong_json_data(
        self,
        class_db_auth_header: dict,
        class_httpx_client: AsyncClient,
        rules_model: RulesModel,
        url_rules,
        class_db_delete_rules_if_exists,
    ):

        for rule_dict in (
            {"rules1": rules_model.rules},
            {"rules_numbered1": rules_model.rules_numbered},  #! api не должен принимать никаких других ключей кроме rules
        ):
            response = await class_httpx_client.post(
                url=url_rules.create,
                headers=class_db_auth_header,
                json=rule_dict,
            )

            assert response.status_code == 422

        for value_type in (
            1,
            3.14,
            True,
            None,
            {"Wrong type test": 1},
            ("Wrong type test",),
            ["Wrong type test"],
        ):
            response = await class_httpx_client.post(
                url=url_rules.create,
                headers=class_db_auth_header,
                json={"rules": value_type},
            )

            assert response.status_code == 422

    async def test_get_rules_after_delete(
        self,
        class_db_auth_header: dict,
        class_httpx_client: AsyncClient,
        url_rules,
        class_prepare_db_delete_rules_if_exists,
    ):
        response = await class_httpx_client.post(
            url=url_rules.get,
            headers=class_db_auth_header,
        )

        assert response.status_code == 200

        content = await task_response_validate(
            class_db_auth_header,
            class_httpx_client,
            response_content=response.content,
            validation_model=TaskMessageSchema,
            expected_success=False,
        )

        assert content.message == TaskResponseMessages.RULES_NOT_FOUND

    async def test_delete_rules_after_delete(
        self,
        class_db_auth_header: dict,
        class_httpx_client: AsyncClient,
        url_rules,
        class_prepare_db_delete_rules_if_exists,
    ):
        response = await class_httpx_client.delete(
            url=url_rules.delete,
            headers=class_db_auth_header,
        )

        assert response.status_code == 200

        content = await task_response_validate(
            class_db_auth_header,
            class_httpx_client,
            response_content=response.content,
            validation_model=TaskMessageSchema,
            expected_success=False,
        )

        assert content.message == TaskResponseMessages.RULES_NOT_FOUND
