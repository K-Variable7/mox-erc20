# Mox ERC20 Token
- A simple ERC20 token implementation using the Mox framework.

## Purpose
- To provide a simple ERC20 token contract using the Mox framework.
- To demonstrate the structure and syntax of Mox smart contracts.
- To serve as a starting point for more complex token implementations.
- To facilitate learning and experimentation with the Mox framework.
- To implement testing and deployment workflows using Mox.
- To explore integration with development tools and environments.
- To showcase best practices in smart contract development with Mox.
- To provide a reference implementation for developers new to Mox and ERC20 tokens.

## Notes
- This is a basic implementation and does not include advanced features like minting, burning, or pausing.
- This contract is for educational purposes and should be thoroughly tested before use in production.
- Testing implementing formatting tools and workflows.

## Fuzz Practice Testing
- Includes stateless and stateful fuzz testing examples in the `contracts/sub_lesson` directory.
- These examples demonstrate how to create solvable fuzz tests using Mox.
- This is practice for learning how to implement fuzz testing in Mox contracts.

## Fuzz Snek Token
- The `tests/test_snek_token.py` file contains a stateful fuzz test for the SnekToken contract.
- The test uses the `boa` testing framework to perform various operations on the token contract.
- The test includes rules for transferring, approving, minting, burning, and transferring from allowances.
- The test maintains internal state to track balances and allowances for accurate testing.

## Testing
- Tests are located in the `tests` directory.
- For coverage tests run `mox test --coverage --cov-report term-missing`.

