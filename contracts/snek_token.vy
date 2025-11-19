# pragma version ^0.4.0
"""
@license MIT
@title Snek Token
@author variable.k
@notice An ownable token contract for SnekMate
"""
# ------------------------------------------------------------------
#                         IERC20 INTERFACE
# ------------------------------------------------------------------
from ethereum.ercs import IERC20

implements: IERC20

# ------------------------------------------------------------------
#                        SNEKMATE LIBRARIES
# ------------------------------------------------------------------
from snekmate.auth import ownable as ow
from snekmate.tokens import erc20


# ------------------------------------------------------------------
#                      INITIALIZERS: OW, ERC20
# ------------------------------------------------------------------
initializes: ow
initializes: erc20[ownable := ow]

# ------------------------------------------------------------------
#                     EXPORT: ERC20 INTERFACE
# ------------------------------------------------------------------
exports: erc20.__interface__

# ------------------------------------------------------------------
#                          STATE VARIABLES
# ------------------------------------------------------------------
NAME: constant(String[25]) = "Snek Token"
SYMBOL: constant(String[5]) = "SNEK"
DECIMALS: constant(uint8) = 18
EIP712_VERSION: constant(String[20]) = "1"
SUPER_MINT_AMOUNT: constant(uint256) = as_wei_value(100, "ether")

# ------------------------------------------------------------------
#                           CONSTRUCTOR
# ------------------------------------------------------------------
@deploy
def __init__(initial_supply: uint256):
    ow.__init__()
    erc20.__init__(NAME, SYMBOL, DECIMALS, NAME, EIP712_VERSION)
    erc20._mint(msg.sender, initial_supply)


# ------------------------------------------------------------------
#                       SUPER MINT CHALLENGE
# ------------------------------------------------------------------
@external
def super_mint():
    amount: uint256 = SUPER_MINT_AMOUNT
    erc20.balanceOf[msg.sender] = erc20.balanceOf[msg.sender] + amount
    log IERC20.Transfer(
        sender=empty(address), receiver=msg.sender, value=amount
    )
    erc20.totalSupply = (
        erc20.totalSupply + amount
    )  # Fixing the total supply update
