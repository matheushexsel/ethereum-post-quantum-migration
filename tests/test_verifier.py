import json
import os

import pytest

from pqeth import slhdsa

SEEDS = (bytes([1]) * 16, bytes([2]) * 16, bytes([3]) * 16)


@pytest.fixture(scope="module")
def keypair():
    return slhdsa.keygen(*SEEDS)


@pytest.fixture(scope="module")
def signature(keypair):
    return slhdsa.sign(b"hello ethereum", keypair[0], b"test")


def test_accepts_valid_signature(harness, keypair, signature):
    assert harness.functions.verify(keypair[1], b"test", b"hello ethereum", signature).call()


@pytest.mark.parametrize("message,ctx", [(b"", b""), (b"a" * 100, b"ctx"), (bytes(32), b"eth-pq-hybrid-account-v0")])
def test_accepts_various_messages_and_contexts(harness, keypair, message, ctx):
    sig = slhdsa.sign(message, keypair[0], ctx)
    assert harness.functions.verify(keypair[1], ctx, message, sig).call()


def test_accepts_randomized_signature(harness, keypair, signature):
    sig = slhdsa.sign(b"hello ethereum", keypair[0], b"test", addrnd=bytes([7]) * 16)
    assert sig != signature
    assert harness.functions.verify(keypair[1], b"test", b"hello ethereum", sig).call()


# One position in each part of the signature: R, FORS secret, FORS path, each hypertree layer.
@pytest.mark.parametrize("position", [0, 16, 40, 2927, 2928, 3500, 4100, 5000, 6000, 7000, 7855])
def test_rejects_any_modified_byte(harness, keypair, signature, position):
    bad = bytearray(signature)
    bad[position] ^= 0x01
    assert not harness.functions.verify(keypair[1], b"test", b"hello ethereum", bytes(bad)).call()


def test_rejects_wrong_message_context_key_and_length(harness, keypair, signature):
    verify = harness.functions.verify
    pk = keypair[1]
    assert not verify(pk, b"test", b"hello ethereuM", signature).call()
    assert not verify(pk, b"tesT", b"hello ethereum", signature).call()
    assert not verify(pk, b"", b"hello ethereum", signature).call()
    other = slhdsa.keygen(SEEDS[0], SEEDS[1], bytes([9]) * 16)[1]
    assert not verify(other, b"test", b"hello ethereum", signature).call()
    assert not verify(pk[:16] + bytes(16), b"test", b"hello ethereum", signature).call()
    assert not verify(pk, b"test", b"hello ethereum", signature[:-1]).call()
    assert not verify(pk, b"test", b"hello ethereum", signature + b"\x00").call()
    assert not verify(pk, b"test", b"hello ethereum", b"").call()
    assert not verify(pk, b"c" * 256, b"hello ethereum", signature).call()


def test_python_and_solidity_agree_on_published_vectors(harness):
    with open(os.path.join(os.path.dirname(__file__), "vectors.json")) as handle:
        vectors = json.load(handle)["signatures"]
    assert len(vectors) >= 3
    for v in vectors:
        pk, ctx, msg, sig = (bytes.fromhex(v[k]) for k in ("public_key", "context", "message", "signature"))
        assert slhdsa.verify(msg, sig, pk, ctx) is v["valid"]
        assert harness.functions.verify(pk, ctx, msg, sig).call() is v["valid"]


def test_matches_independent_implementation(harness, keypair):
    ref = pytest.importorskip("slhdsa")
    sk, pk = keypair
    ref_sk = ref.SecretKey((sk[:16], sk[16:32], sk[32:48], sk[48:]), ref.sha2_128s)
    for i in range(3):
        msg = b"independent %d" % i
        sig = ref_sk.sign_pure(msg, True, b"ctx")
        assert harness.functions.verify(pk, b"ctx", msg, sig).call()


def test_gas_is_within_documented_bound(w3, harness, keypair, signature):
    tx = harness.functions.verify(keypair[1], b"test", b"hello ethereum", signature).transact(
        {"from": w3.eth.accounts[0], "gas": 3_000_000}
    )
    gas = w3.eth.get_transaction_receipt(tx).gasUsed
    assert 700_000 < gas < 1_200_000, gas
