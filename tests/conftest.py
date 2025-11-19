import pytest  # type: ignore

from script.deploy import deploy  # type: ignore


@pytest.fixture
def snek_token():
    return deploy()
