from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import pytest_asyncio
from core.models.moderation_rule import ModerationRule
from core.taskiq.task_messages import TaskResponseMessages
from sqlalchemy import select

from tests.testing_core.schemas.rules import RulesValidationSchema

if TYPE_CHECKING:
    from core.models.user import User
    from sqlalchemy.ext.asyncio import AsyncSession


@pytest_asyncio.fixture(scope="function", loop_scope="class")
async def class_rules_db_presence_check(
    request,
    class_db_user: User,
    class_session: AsyncSession,
):

    yield

    disable_validation = request.node.get_closest_marker("disable_validation")

    query = select(ModerationRule).where(ModerationRule.user_id == class_db_user.id)
    sqla_result = await class_session.execute(query)
    moderation_rules = sqla_result.scalar_one_or_none()

    if moderation_rules is None:
        pytest.fail(TaskResponseMessages.RULES_NOT_FOUND.value)

    if not disable_validation:
        RulesValidationSchema(
            rules=moderation_rules.rules,
            rules_numbered=moderation_rules.rules_numbered,
        )


@pytest_asyncio.fixture(scope="function", loop_scope="class")
async def class_rules_db_presence_check_with_delete(
    request,
    class_db_user: User,
    class_session: AsyncSession,
    class_db_delete_rules,
):

    yield

    disable_validation = request.node.get_closest_marker("disable_validation")

    query = select(ModerationRule).where(ModerationRule.user_id == class_db_user.id)
    sqla_result = await class_session.execute(query)
    moderation_rules = sqla_result.scalar_one_or_none()

    if moderation_rules is None:
        pytest.fail(TaskResponseMessages.RULES_NOT_FOUND.value)

    if not disable_validation:
        RulesValidationSchema(
            rules=moderation_rules.rules,
            rules_numbered=moderation_rules.rules_numbered,
        )
