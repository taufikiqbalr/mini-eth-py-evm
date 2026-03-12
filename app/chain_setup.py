from eth import constants
from eth.chains.base import MiningChain
from eth.db.atomic import AtomicDB
from eth.tools.builder.chain import disable_pow_check
from eth.vm.forks.byzantium import ByzantiumVM

from .config import GENESIS_PARAMS, GENESIS_STATE


def build_chain():
    """
    Create a miniature local Ethereum chain with:
    - in-memory database
    - Byzantium VM
    - custom genesis params
    - pre-funded sender account
    - PoW validation disabled for local teaching/demo use
    """
    base_chain_class = MiningChain.configure(
        __name__="MiniEthereumChain",
        vm_configuration=(
            (constants.GENESIS_BLOCK_NUMBER, ByzantiumVM),
        ),
    )

    # Disable PoW validation so we can mine blocks locally without
    # computing a real PoW nonce/mix_hash.
    chain_class = disable_pow_check(base_chain_class)

    chain = chain_class.from_genesis(
        AtomicDB(),
        GENESIS_PARAMS,
        GENESIS_STATE,
    )
    return chain


def mine_pending_block(chain):
    """
    Mine the pending block without PoW checks.
    This is the most reliable setup for a classroom lab.
    """
    parent_header = chain.get_canonical_head()
    mined_block = chain.mine_block(timestamp=parent_header.timestamp + 1)
    return mined_block