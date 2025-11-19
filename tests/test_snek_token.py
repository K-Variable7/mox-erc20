from hypothesis.stateful import RuleBasedStateMachine, rule, invariant  # type: ignore
from script.deploy import deploy  # type: ignore
import boa  # type: ignore
from boa.test.strategies import strategy  # type: ignore
from hypothesis import settings, assume  # type: ignore


# ------------------------------------------------------------------
#                 STATEFUL FUZZ TESTING SNEKTOKEN
# ------------------------------------------------------------------
class SnekTokenStateMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.contract = deploy()
        self.owner = self.contract.owner()
        self.user1 = boa.env.generate_address("user1")
        self.user2 = boa.env.generate_address("user2")
        # Track balances in test state for invariants
        self.balances = {
            self.owner: self.contract.balanceOf(self.owner),
            self.user1: 0,
            self.user2: 0,
        }
        self.total_supply = self.contract.totalSupply()
        self.allowances = {}  # (owner, spender) -> amount

    @rule(recipient=strategy("address"), amount=strategy("uint256"))
    def transfer(self, recipient, amount):
        assume(recipient != "0x" + "0" * 40)  # Avoid zero address
        assume(self.owner != "0x" + "0" * 40)  # Owner not renounced
        sender = self.owner  # For simplicity, always from owner
        if self.balances.get(sender, 0) >= amount:
            with boa.env.prank(sender):
                self.contract.transfer(recipient, amount)
            self.balances[sender] = self.balances.get(sender, 0) - amount
            self.balances[recipient] = self.balances.get(recipient, 0) + amount

    @rule(spender=strategy("address"), amount=strategy("uint256"))
    def approve(self, spender, amount):
        assume(spender != "0x" + "0" * 40)  # Avoid zero address
        assume(self.owner != "0x" + "0" * 40)  # Owner not renounced
        owner = self.owner
        with boa.env.prank(owner):
            self.contract.approve(spender, amount)
        self.allowances[(owner, spender)] = amount

    @rule(recipient=strategy("address"), amount=strategy("uint256"))
    def transfer_from(self, recipient, amount):
        assume(recipient != "0x" + "0" * 40)  # Avoid zero address
        owner = self.owner
        spender = self.user1
        allowance = self.allowances.get((owner, spender), 0)
        if allowance >= amount and self.balances.get(owner, 0) >= amount:
            with boa.env.prank(spender):
                self.contract.transferFrom(owner, recipient, amount)
            self.allowances[(owner, spender)] = allowance - amount
            self.balances[owner] = self.balances.get(owner, 0) - amount
            self.balances[recipient] = self.balances.get(recipient, 0) + amount

    @rule(recipient=strategy("address"), amount=strategy("uint256"))
    def mint(self, recipient, amount):
        assume(recipient != "0x" + "0" * 40)  # Avoid zero address
        assume(amount <= 10**18 * 10**6)  # Avoid overflow
        assume(self.owner != "0x" + "0" * 40)  # Owner not renounced
        minter = self.owner
        with boa.env.prank(minter):
            self.contract.mint(recipient, amount)
        self.balances[recipient] = self.balances.get(recipient, 0) + amount
        self.total_supply += amount

    @rule(amount=strategy("uint256"))
    def burn(self, amount):
        burner = self.user1
        assume(amount <= self.balances.get(burner, 0))
        with boa.env.prank(burner):
            self.contract.burn(amount)
        self.balances[burner] = self.balances.get(burner, 0) - amount
        self.total_supply -= amount

    @rule(owner=strategy("address"), amount=strategy("uint256"))
    def burn_from(self, owner, amount):
        assume(owner != "0x" + "0" * 40)  # Avoid zero address
        burner = self.user1
        allowance = self.allowances.get((owner, burner), 0)
        assume(amount <= allowance and amount <= self.balances.get(owner, 0))
        with boa.env.prank(burner):
            self.contract.burn_from(owner, amount)
        self.allowances[(owner, burner)] = allowance - amount
        self.balances[owner] = self.balances.get(owner, 0) - amount
        self.total_supply -= amount

    @rule(new_owner=strategy("address"))
    def transfer_ownership(self, new_owner):
        assume(new_owner != "0x" + "0" * 40)  # Avoid zero address
        current_owner = self.owner
        with boa.env.prank(current_owner):
            self.contract.transfer_ownership(new_owner)
        self.owner = new_owner

    @rule()
    def renounce_ownership(self):
        current_owner = self.owner
        with boa.env.prank(current_owner):
            self.contract.renounce_ownership()
        self.owner = "0x" + "0" * 40  # Empty address

    @invariant()
    def total_supply_consistency(self):
        assert self.contract.totalSupply() == self.total_supply

    @invariant()
    def balance_sum_equals_total_supply(self):
        total_balances = sum(self.balances.values())
        assert total_balances == self.contract.totalSupply()

    @invariant()
    def allowance_consistency(self):
        # Check a few allowances
        for (owner, spender), expected in self.allowances.items():
            actual = self.contract.allowance(owner, spender)
            assert actual == expected


TestSnekTokenFuzzing = SnekTokenStateMachine.TestCase
TestSnekTokenFuzzing.settings = settings(max_examples=50, stateful_step_count=20)
