import pytest

pytest_plugins = ["tests.testing_core.fixtures"]

pytest.register_assert_rewrite("tests.testing_core.additional_checks")
pytest.register_assert_rewrite("tests.testing_core.schemas.rules")
