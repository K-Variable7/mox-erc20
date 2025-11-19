from script.deploy import deploy, INITIAL_SUPPLY
import boa  # type: ignore

RANDOM_USER = boa.env.generate_address("random_user")


def test_token_supply():
    snek_token = deploy()
    assert snek_token.totalSupply() == INITIAL_SUPPLY


def test_token_emits_event():
    snek_token = deploy()
    with boa.env.prank(snek_token.owner()):
        snek_token.transfer(RANDOM_USER, INITIAL_SUPPLY)
        logs = snek_token.get_logs()
        log_owner = logs[0].sender
        assert log_owner == snek_token.owner()
    assert snek_token.balanceOf(RANDOM_USER) == INITIAL_SUPPLY


def test_token_transfer():
    snek_token = deploy()
    transfer_amount = INITIAL_SUPPLY // 2
    with boa.env.prank(snek_token.owner()):
        snek_token.transfer(RANDOM_USER, transfer_amount)
    assert snek_token.balanceOf(RANDOM_USER) == transfer_amount
    assert snek_token.balanceOf(snek_token.owner()) == INITIAL_SUPPLY - transfer_amount


def test_token_approval_and_transfer_from():
    snek_token = deploy()
    approve_amount = INITIAL_SUPPLY // 3
    transfer_amount = approve_amount // 2

    with boa.env.prank(snek_token.owner()):
        snek_token.approve(RANDOM_USER, approve_amount)

    with boa.env.prank(RANDOM_USER):
        snek_token.transferFrom(snek_token.owner(), RANDOM_USER, transfer_amount)

    assert snek_token.balanceOf(RANDOM_USER) == transfer_amount
    assert (
        snek_token.allowance(snek_token.owner(), RANDOM_USER)
        == approve_amount - transfer_amount
    )


def test_token_insufficient_balance():
    snek_token = deploy()
    excessive_amount = INITIAL_SUPPLY + 1

    with boa.env.prank(RANDOM_USER):
        try:
            snek_token.transfer(snek_token.owner(), excessive_amount)
            assert False, "Transfer should have failed due to insufficient balance"
        except Exception as e:
            assert "transfer amount exceeds balance" in str(e).lower()


def test_token_insufficient_allowance():
    snek_token = deploy()
    approve_amount = INITIAL_SUPPLY // 4
    excessive_transfer_amount = approve_amount + 1

    with boa.env.prank(snek_token.owner()):
        snek_token.approve(RANDOM_USER, approve_amount)

    with boa.env.prank(RANDOM_USER):
        try:
            snek_token.transferFrom(
                snek_token.owner(), RANDOM_USER, excessive_transfer_amount
            )
            assert False, (
                "TransferFrom should have failed due to insufficient allowance"
            )
        except Exception as e:
            assert "insufficient allowance" in str(e).lower()


def test_super_mint():
    snek_token = deploy()
    mint_amount = 100 * 10**18  # super_mint mints 100 ether

    with boa.env.prank(RANDOM_USER):
        snek_token.super_mint()

    assert snek_token.balanceOf(RANDOM_USER) == mint_amount
    assert snek_token.totalSupply() == INITIAL_SUPPLY + mint_amount
