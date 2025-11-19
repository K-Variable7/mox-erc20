from hypothesis.stateful import RuleBasedStateMachine, rule  # type: ignore
from contracts.sub_lesson import stateful_fuzz_solvable  # type: ignore
from boa.test.strategies import strategy  # type: ignore
from hypothesis import settings  # type: ignore


# ------------------------------------------------------------------
#                      STATEFUL FUZZ TESTING
# ------------------------------------------------------------------
class StatefulFuzzer(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.contract = stateful_fuzz_solvable.deploy()
        print("Deployed contract!")  # Debug print

    # "Rule" -> Actions, and can have properties / invariants
    # "Invariant" -> Properties that should always hold true
    @rule(new_number=strategy("uint256"))  # 0, MaxUINT256
    def change_number(self, new_number):
        self.contract.change_number(new_number)
        print(f"         Called change_number with {new_number}")  # Debug print

    @rule(input=strategy("uint256"))  # 0, MaxUINT256
    def input_number_returns_itself(self, input):
        response = self.contract.always_returns_input_number(input)
        print(f"        Called always_returns with {input}")  # Debug print
        assert response == input, f"Expected {input}, got {response}"


TestStatefulFuzzing = StatefulFuzzer.TestCase
# To run this test, use the command: [ mox test -k TestStatefulFuzzing ]
TestStatefulFuzzing.settings = settings(max_examples=100, stateful_step_count=10)
# [ Customize settings as needed ] -- [ max_examples and steps ]
# ----------------------------------------------------------------------------------
