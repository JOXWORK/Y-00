from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import pytest_asyncio
from core.models.moderation_rule import ModerationRule
from sqlalchemy import select

from .rules_messages import PytestMessages

if TYPE_CHECKING:
    from core.models.user import User
    from sqlalchemy.ext.asyncio import AsyncSession


@pytest_asyncio.fixture(scope="function", loop_scope="class")
async def class_db_delete_rules(class_db_user: User, class_session: AsyncSession):

    yield

    query = select(ModerationRule).where(ModerationRule.user_id == class_db_user.id)
    sqla_result = await class_session.execute(query)
    moderation_rule = sqla_result.scalar_one_or_none()

    if moderation_rule is None:
        pytest.fail(PytestMessages.RULES_NOT_FOUND)

    await class_session.delete(moderation_rule)
    await class_session.commit()


@pytest_asyncio.fixture(scope="function", loop_scope="class")
async def class_db_delete_rules_if_exists(class_db_user: User, class_session: AsyncSession):

    yield

    query = select(ModerationRule).where(ModerationRule.user_id == class_db_user.id)
    sqla_result = await class_session.execute(query)
    moderation_rule = sqla_result.scalar_one_or_none()

    if moderation_rule is not None:
        await class_session.delete(moderation_rule)
        await class_session.commit()


@pytest_asyncio.fixture(scope="function", loop_scope="class")
async def class_prepare_db_delete_rules_if_exists(class_db_user: User, class_session: AsyncSession):
    query = select(ModerationRule).where(ModerationRule.user_id == class_db_user.id)
    sqla_result = await class_session.execute(query)
    moderation_rule = sqla_result.scalar_one_or_none()

    if moderation_rule is not None:
        await class_session.delete(moderation_rule)
        await class_session.commit()

    yield
