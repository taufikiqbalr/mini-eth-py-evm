from eth_utils import encode_hex

from .chain_setup import build_chain, mine_pending_block
from .config import (
    RECEIVER_ADDRESS,
    SENDER_ADDRESS,
    SENDER_PRIVATE_KEY,
    TRANSFER_VALUE_WEI,
    TX_GAS,
    TX_GAS_PRICE,
)


def wei_to_eth_str(value_wei: int) -> str:
    return f"{value_wei / 10**18:.18f}".rstrip("0").rstrip(".")


def get_canonical_state(chain):
    head = chain.get_canonical_head()
    vm = chain.get_vm(head)
    return vm.state, head


def print_account_state(chain, title: str):
    state, head = get_canonical_state(chain)

    sender_balance = state.get_balance(SENDER_ADDRESS)
    receiver_balance = state.get_balance(RECEIVER_ADDRESS)
    sender_nonce = state.get_nonce(SENDER_ADDRESS)
    receiver_nonce = state.get_nonce(RECEIVER_ADDRESS)

    print(f"\n=== {title} ===")
    print(f"Canonical head block : {head.block_number}")
    print(f"Canonical head hash  : {encode_hex(head.hash)}")
    print()

    print(f"Sender   : {encode_hex(SENDER_ADDRESS)}")
    print(f"Balance  : {sender_balance} wei ({wei_to_eth_str(sender_balance)} ETH)")
    print(f"Nonce    : {sender_nonce}")

    print()

    print(f"Receiver : {encode_hex(RECEIVER_ADDRESS)}")
    print(f"Balance  : {receiver_balance} wei ({wei_to_eth_str(receiver_balance)} ETH)")
    print(f"Nonce    : {receiver_nonce}")

    return sender_balance, receiver_balance, sender_nonce, receiver_nonce


def main():
    print("Mini Ethereum Chain Lab 1")
    print("-" * 40)

    chain = build_chain()

    genesis_header = chain.get_canonical_block_header_by_number(0)
    print(f"Genesis block number : {genesis_header.block_number}")
    print(f"Genesis block hash   : {encode_hex(genesis_header.hash)}")

    sender_before, receiver_before, sender_nonce_before, _ = print_account_state(
        chain, "Before transaction"
    )

    # For creating the tx, using the current pending VM is fine
    vm = chain.get_vm()
    nonce = vm.state.get_nonce(SENDER_ADDRESS)

    unsigned_tx = vm.create_unsigned_transaction(
        nonce=nonce,
        gas_price=TX_GAS_PRICE,
        gas=TX_GAS,
        to=RECEIVER_ADDRESS,
        value=TRANSFER_VALUE_WEI,
        data=b"",
    )

    signed_tx = unsigned_tx.as_signed_transaction(SENDER_PRIVATE_KEY)

    print("\nTransaction created")
    print(f"Tx hash     : {encode_hex(signed_tx.hash)}")
    print(f"From        : {encode_hex(SENDER_ADDRESS)}")
    print(f"To          : {encode_hex(RECEIVER_ADDRESS)}")
    print(f"Value       : {TRANSFER_VALUE_WEI} wei ({wei_to_eth_str(TRANSFER_VALUE_WEI)} ETH)")
    print(f"Gas         : {TX_GAS}")
    print(f"Gas price   : {TX_GAS_PRICE}")

    apply_result = chain.apply_transaction(signed_tx)

    if isinstance(apply_result, tuple) and len(apply_result) == 3:
        pending_block, receipt, computation = apply_result
        print(f"Receipt gas used: {receipt.gas_used}")
        print(f"Computation is_error: {computation.is_error}")
        if computation.is_error:
            print(f"Computation error: {computation._error}")

    print("\nTransaction applied to pending block")
    print(f"apply_transaction() returned type: {type(apply_result)}")

    if isinstance(apply_result, tuple):
        print(f"apply_transaction() tuple length: {len(apply_result)}")

        # MiningChain.apply_transaction() commonly returns:
        # (block, receipt, computation)
        if len(apply_result) == 3:
            pending_block, receipt, computation = apply_result

            print(f"Receipt gas used: {getattr(receipt, 'gas_used', 'N/A')}")

            if hasattr(computation, "is_error"):
                print(f"Computation is_error: {computation.is_error}")

            if hasattr(computation, "error"):
                print(f"Computation error: {computation.error}")

    mined_block = mine_pending_block(chain)

    print("\nBlock mined")
    print(f"Block number: {mined_block.number}")
    print(f"Block hash  : {encode_hex(mined_block.hash)}")

    sender_after, receiver_after, sender_nonce_after, _ = print_account_state(
        chain, "After transaction"
    )

    assert receiver_after - receiver_before == TRANSFER_VALUE_WEI, (
        "Receiver balance did not increase by the transfer value."
    )

    assert sender_before - sender_after == TRANSFER_VALUE_WEI, (
        "Sender balance did not decrease by exactly the transfer value."
    )

    assert sender_nonce_after == sender_nonce_before + 1, (
        "Sender nonce did not increment by 1."
    )

    print("\nChecks passed")
    print("- Receiver gained 1 ETH")
    print("- Sender lost 1 ETH")
    print("- Sender nonce increased by 1")


if __name__ == "__main__":
    main()