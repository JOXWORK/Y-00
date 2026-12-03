import pytest
import pytest_asyncio
from core.models.user import User
from core.tasks.moderation_rules.get_moderation_rules import GetModerationRules

from tests.testing_core.schemas.rules import RulesValidationSchema


@pytest_asyncio.fixture(scope="class", loop_scope="class")
async def class_rules_db_presence_check(class_db_user: User):

    yield

    get_task_response = await GetModerationRules(class_db_user.id)
    print(get_task_response.content)

    if not get_task_response.successful:
        pytest.fail("Rules get task finished with exception")

    content = get_task_response.content
    RulesValidationSchema(
        rules=content["rules"],
        rules_numbered=content["rules_numbered"],
    )
