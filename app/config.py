from eth_typing import Address
from eth_keys import keys
from eth_utils import decode_hex, to_wei

SENDER_PRIVATE_KEY = keys.PrivateKey(
    decode_hex("0x45a915e4d060149eb4365960e6a7a45f334393093061116b197e3240065ff2d8")
)
SENDER_ADDRESS = Address(SENDER_PRIVATE_KEY.public_key.to_canonical_address())

# Use a normal receiver address derived from another private key
RECEIVER_PRIVATE_KEY = keys.PrivateKey(
    decode_hex("0x15a915e4d060149eb4365960e6a7a45f334393093061116b197e3240065ff2d9")
)
RECEIVER_ADDRESS = Address(RECEIVER_PRIVATE_KEY.public_key.to_canonical_address())

TRANSFER_VALUE_WEI = to_wei(1, "ether")
TX_GAS_PRICE = 0
TX_GAS = 21000

GENESIS_PARAMS = {
    "difficulty": 1,
    "gas_limit": 3_141_592,
    "timestamp": 1_704_067_200,
}

GENESIS_STATE = {
    SENDER_ADDRESS: {
        "balance": to_wei(100, "ether"),
        "nonce": 0,
        "code": b"",
        "storage": {},
    }
}