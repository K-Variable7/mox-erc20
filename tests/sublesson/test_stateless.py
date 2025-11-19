import pytest  # type: ignore
from contracts.sub_lesson import stateless_fuzz_solvable  # type: ignore
from hypothesis import given, HealthCheck, settings  # type: ignore
from boa.test.strategies import strategy  # type: ignore


# ------------------------------------------------------------------
#                      STATELESS FUZZ TESTING
# ------------------------------------------------------------------
@pytest.fixture(scope="function")
def contract():
    return stateless_fuzz_solvable.deploy()


# ------------------------------------------------------------------
#                      STATELESS FUZZ TESTING
# ------------------------------------------------------------------
@settings(
    max_examples=1000, suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(input=strategy("uint256"))  # 0, MaxUINT256
def test_always_returns_input(contract, input):
    print(input)
    assert contract.always_returns_input_number(input) == input
