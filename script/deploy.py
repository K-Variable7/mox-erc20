from contracts import snek_token  # type: ignore
from eth_utils import to_wei  # type: ignore
from moccasin.boa_tools import VyperContract  # type: ignore
from moccasin.config import get_active_network  # type: ignore

INITIAL_SUPPLY = to_wei(1000, "ether")


def deploy() -> VyperContract:
    snek_contract = snek_token.deploy(INITIAL_SUPPLY)
    print(f"Snek Token deployed at: {snek_contract.address}")
    return snek_contract


def moccasin_main() -> VyperContract:
    contract = deploy()

    active_network = get_active_network()
    if active_network.has_explorer():
        result = active_network.moccasin_verify(contract)
        print(f"Verification submitted: {result}")
        result.wait_for_verification()

    return contract
