from pqeth.exposure import SAFE_GET_OWNERS, SAFE_GET_THRESHOLD, assess

EOA_USED = "0x" + "a1" * 20
EOA_FRESH = "0x" + "b2" * 20
EOA_FRESH_2 = "0x" + "b3" * 20
DELEGATED = "0x" + "c3" * 20
CONTRACT = "0x" + "d4" * 20


def word(n):
    return n.to_bytes(32, "big").hex()


def fake_node(safes=None):
    """A JSON-RPC stand-in with a few accounts and optional Safe-like contracts."""
    safes = safes or {}
    state = {
        EOA_USED: ("0x", 5), EOA_FRESH: ("0x", 0), EOA_FRESH_2: ("0x", 0),
        DELEGATED: ("0xef0100" + "11" * 20, 3), CONTRACT: ("0x6080", 1),
    }
    for safe in safes:
        state[safe] = ("0x6080", 1)

    def rpc(method, params):
        address = params[0]["to"] if method == "eth_call" else params[0]
        if method == "eth_getCode":
            return state[address][0]
        if method == "eth_getTransactionCount":
            return hex(state[address][1])
        if method == "eth_getBalance":
            return hex(10**18)
        if method == "eth_call":
            if address not in safes:
                raise RuntimeError("execution reverted")
            owners, threshold = safes[address]
            if params[0]["data"] == SAFE_GET_OWNERS:
                return "0x" + word(32) + word(len(owners)) + "".join("00" * 12 + o[2:] for o in owners)
            if params[0]["data"] == SAFE_GET_THRESHOLD:
                return "0x" + word(threshold)
        raise AssertionError(method)

    return rpc


def test_eoa_classification():
    rpc = fake_node()
    used, fresh, delegated = assess(rpc, EOA_USED), assess(rpc, EOA_FRESH), assess(rpc, DELEGATED.upper().replace("0X", "0x"))
    assert (used.kind, used.exposed, used.nonce) == ("eoa", "yes", 5)
    assert (fresh.kind, fresh.exposed) == ("eoa", "no-onchain-evidence")
    assert (delegated.kind, delegated.exposed) == ("eoa-delegated", "yes")
    assert used.balance_wei == 10**18


def test_unknown_contract():
    result = assess(fake_node(), CONTRACT)
    assert (result.kind, result.exposed) == ("contract", "unknown")


def test_safe_exposure_depends_on_threshold():
    safe = "0x" + "e5" * 20
    owners = [EOA_USED, EOA_FRESH, EOA_FRESH_2]
    one_of_three = assess(fake_node({safe: (owners, 1)}), safe)
    two_of_three = assess(fake_node({safe: (owners, 2)}), safe)
    assert (one_of_three.kind, one_of_three.exposed) == ("safe", "yes")
    assert (two_of_three.exposed, two_of_three.threshold) == ("partially", 2)
    assert [o.exposed for o in two_of_three.owners] == ["yes", "no-onchain-evidence", "no-onchain-evidence"]
    clean = assess(fake_node({safe: ([EOA_FRESH, EOA_FRESH_2], 2)}), safe)
    assert clean.exposed == "no-onchain-evidence"
    assert two_of_three.to_dict()["owners"][0]["address"] == EOA_USED
