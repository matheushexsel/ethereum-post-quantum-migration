"""Classify how exposed an Ethereum address is to an attacker who can break secp256k1.

An externally owned account (EOA) reveals its public key the first time it
sends a transaction, because the key is recoverable from the signature. A
smart account is only as strong as the keys that control it.

Limits that cannot be removed from the outside: an EOA that never sent a
transaction may still have revealed its key by signing an off-chain message
(a permit, an order, a login), and that leaves no trace on-chain.
"""
import json
import urllib.request
from dataclasses import dataclass, field

EIP7702_PREFIX = "0xef0100"
SAFE_GET_OWNERS = "0xa0e67e2b"
SAFE_GET_THRESHOLD = "0xe75235b8"
MAX_DEPTH = 3


def http_rpc(url):
    """Returns a function(method, params) that calls a JSON-RPC endpoint."""

    def call(method, params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=30) as response:
            reply = json.load(response)
        if "error" in reply:
            raise RuntimeError(reply["error"])
        return reply["result"]

    return call


@dataclass
class Assessment:
    address: str
    kind: str  # eoa | eoa-delegated | safe | contract
    exposed: str  # yes | no-onchain-evidence | partially | unknown
    balance_wei: int
    nonce: int = 0
    reason: str = ""
    threshold: int = 0
    owners: list = field(default_factory=list)

    def to_dict(self):
        out = {k: v for k, v in self.__dict__.items() if k != "owners"}
        out["owners"] = [o.to_dict() for o in self.owners]
        return out


def _decode_addresses(result):
    data = bytes.fromhex(result[2:])
    if len(data) < 64:
        return None
    count = int.from_bytes(data[32:64], "big")
    if count == 0 or count > 256 or len(data) < 64 + 32 * count:
        return None
    return ["0x" + data[64 + 32 * i + 12:96 + 32 * i].hex() for i in range(count)]


def _try_call(rpc, address, selector):
    try:
        return rpc("eth_call", [{"to": address, "data": selector}, "latest"])
    except Exception:  # a revert or an RPC error both mean "not this kind of contract"
        return None


def assess(rpc, address, depth=0):
    """Returns an Assessment for `address` using the JSON-RPC function `rpc`."""
    address = address.lower()
    code = rpc("eth_getCode", [address, "latest"])
    balance = int(rpc("eth_getBalance", [address, "latest"]), 16)
    nonce = int(rpc("eth_getTransactionCount", [address, "latest"]), 16)

    if code in ("0x", "0x0"):
        if nonce > 0:
            return Assessment(address, "eoa", "yes", balance, nonce,
                              "has sent transactions, so its public key is recoverable from the chain")
        return Assessment(address, "eoa", "no-onchain-evidence", balance, nonce,
                          "never sent a transaction; off-chain signatures cannot be ruled out")

    if code.startswith(EIP7702_PREFIX):
        return Assessment(address, "eoa-delegated", "yes", balance, nonce,
                          "EIP-7702 delegation was set by a signed transaction and the original key keeps full control")

    owners_raw = _try_call(rpc, address, SAFE_GET_OWNERS)
    threshold_raw = _try_call(rpc, address, SAFE_GET_THRESHOLD)
    owners = _decode_addresses(owners_raw) if owners_raw and owners_raw != "0x" else None
    if owners and threshold_raw and len(threshold_raw) >= 66 and depth < MAX_DEPTH:
        threshold = int(threshold_raw, 16)
        assessed = [assess(rpc, owner, depth + 1) for owner in owners]
        exposed_count = sum(1 for o in assessed if o.exposed in ("yes", "partially"))
        if exposed_count >= threshold:
            exposed, reason = "yes", "%d of %d owners are exposed, which meets the threshold of %d" % (
                exposed_count, len(owners), threshold)
        elif exposed_count:
            exposed, reason = "partially", "%d of %d owners are exposed, below the threshold of %d" % (
                exposed_count, len(owners), threshold)
        else:
            exposed, reason = "no-onchain-evidence", "no owner has revealed a public key on-chain"
        return Assessment(address, "safe", exposed, balance, nonce, reason, threshold, assessed)

    return Assessment(address, "contract", "unknown", balance, nonce,
                      "contract with an unrecognised control structure; review its owner and upgrade keys by hand")
