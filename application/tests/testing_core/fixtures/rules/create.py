from __future__ import annotations

from typing import TYPE_CHECKING

from core.models.moderation_rule import ModerationRule

if TYPE_CHECKING:
    from core.models.user import User
    from sqlalchemy.ext.asyncio import AsyncSession


import pytest
import pytest_asyncio
from sqlalchemy import select

from tests.testing_core.schemas.rules import RulesModel


@pytest.fixture(scope="class")
def moderation_rules():
    return {
        "rules": {
            "запрещена реклама": "ban",
            "запрещен спам": "mute",
            "запрещены оскорбления": "жick",
            "запрещена скрытая реклама": "ban",
            "запрещена реклама профиля": "ban",
            "запрещена реклама 18+ и не легальных ресурсов": "ban",
            "запрещена реклама игорных сервисов": "ban",
        }
    }


@pytest.fixture(scope="class")
def rules_model():
    return RulesModel()


@pytest_asyncio.fixture(scope="function", loop_scope="class")
async def class_db_rules(
    request,
    class_db_user: User,
    rules_model: RulesModel,
    class_session: AsyncSession,
):
    delete_marker = request.node.get_closest_marker("delete_rules")
    user_id = class_db_user.id

    query = select(ModerationRule).where(ModerationRule.user_id == user_id)
    sqla_result = await class_session.execute(query)
    moderation_rule = sqla_result.scalar_one_or_none()

    if moderation_rule:
        moderation_rule.rules = rules_model.rules
        moderation_rule.rules_numbered = rules_model.rules_numbered
    else:
        moderation_rule = ModerationRule(
            user_id=user_id,
            rules=rules_model.rules,
            rules_numbered=rules_model.rules_numbered,
        )

    class_session.add(moderation_rule)

    await class_session.commit()

    yield

    if delete_marker:
        await class_session.delete(moderation_rule)
        await class_session.commit()
