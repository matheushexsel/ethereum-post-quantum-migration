import pytest
from eth_tester.exceptions import TransactionFailed

from conftest import Signer, deploy

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
ETHER = 10**18
RECIPIENT = "0x00000000000000000000000000000000000000A1"


@pytest.fixture
def account(w3, artifacts, owner):
    return deploy(w3, artifacts, "HybridAccount", owner.address, owner.pq_pk, value=ETHER)


def signed_call(account, signer, to, value, data=b"", nonce=None):
    nonce = account.functions.nonce().call() if nonce is None else nonce
    digest = account.functions.executionDigest(nonce, to, value, data).call()
    return account.functions.execute(to, value, data, signer.ecdsa_sign(digest), signer.pq_sign(digest))


def send(w3, call):
    tx = call.transact({"from": w3.eth.accounts[1], "gas": 3_000_000})  # a relayer, not the owner
    receipt = w3.eth.get_transaction_receipt(tx)
    if receipt.status != 1:  # explicit gas skips estimation, so a revert shows up here
        raise TransactionFailed("reverted")
    return receipt


def test_transfer_with_both_signatures(w3, account, owner):
    before = w3.eth.get_balance(RECIPIENT)
    receipt = send(w3, signed_call(account, owner, RECIPIENT, 1000))
    assert w3.eth.get_balance(RECIPIENT) == before + 1000
    assert account.functions.nonce().call() == 1
    assert receipt.gasUsed < 1_300_000


def test_each_signature_is_required(w3, account, owner, stranger):
    digest = account.functions.executionDigest(0, RECIPIENT, 1000, b"").call()
    good_ecdsa, good_pq = owner.ecdsa_sign(digest), owner.pq_sign(digest)
    execute = account.functions.execute
    # A quantum attacker who forged ECDSA but not SLH-DSA, and the reverse.
    for ecdsa_sig, pq_sig in (
        (good_ecdsa, stranger.pq_sign(digest)),
        (stranger.ecdsa_sign(digest), good_pq),
        (good_ecdsa, b""),
        (b"", good_pq),
    ):
        with pytest.raises(TransactionFailed):
            send(w3, execute(RECIPIENT, 1000, b"", ecdsa_sig, pq_sig))
    assert account.functions.nonce().call() == 0
    assert w3.eth.get_balance(account.address) == ETHER
    send(w3, execute(RECIPIENT, 1000, b"", good_ecdsa, good_pq))


def test_replay_and_parameter_changes_rejected(w3, account, owner):
    digest = account.functions.executionDigest(0, RECIPIENT, 1000, b"").call()
    sigs = owner.ecdsa_sign(digest), owner.pq_sign(digest)
    execute = account.functions.execute
    for to, value, data in ((RECIPIENT, 1001, b""), (w3.eth.accounts[2], 1000, b""), (RECIPIENT, 1000, b"\x01")):
        with pytest.raises(TransactionFailed):
            send(w3, execute(to, value, data, *sigs))
    send(w3, execute(RECIPIENT, 1000, b"", *sigs))
    with pytest.raises(TransactionFailed):  # same signatures, nonce has moved on
        send(w3, execute(RECIPIENT, 1000, b"", *sigs))


def test_signatures_are_bound_to_one_account(w3, artifacts, account, owner):
    twin = deploy(w3, artifacts, "HybridAccount", owner.address, owner.pq_pk, value=ETHER)
    digest = account.functions.executionDigest(0, RECIPIENT, 1000, b"").call()
    assert digest != twin.functions.executionDigest(0, RECIPIENT, 1000, b"").call()
    with pytest.raises(TransactionFailed):
        send(w3, twin.functions.execute(RECIPIENT, 1000, b"", owner.ecdsa_sign(digest), owner.pq_sign(digest)))


def test_malleated_ecdsa_signature_rejected(w3, account, owner):
    digest = account.functions.executionDigest(0, RECIPIENT, 1000, b"").call()
    sig = owner.ecdsa_sign(digest)
    s = SECP256K1_N - int.from_bytes(sig[32:64], "big")
    flipped = sig[:32] + s.to_bytes(32, "big") + bytes([55 - sig[64]])
    with pytest.raises(TransactionFailed):
        send(w3, account.functions.execute(RECIPIENT, 1000, b"", flipped, owner.pq_sign(digest)))


def test_key_rotation_needs_both_current_keys(w3, account, owner):
    new = Signer(0x31)
    with pytest.raises(TransactionFailed):  # direct call, not through execute
        account.functions.setKeys(new.address, new.pq_pk).transact({"from": w3.eth.accounts[0]})
    data = account.encode_abi("setKeys", args=[new.address, new.pq_pk])
    send(w3, signed_call(account, owner, account.address, 0, data))
    assert account.functions.ecdsaSigner().call() == new.address
    assert account.functions.pqPublicKey().call() == new.pq_pk
    with pytest.raises(TransactionFailed):
        send(w3, signed_call(account, owner, RECIPIENT, 1000))
    send(w3, signed_call(account, new, RECIPIENT, 1000))


def test_failed_inner_call_reverts_and_keeps_nonce(w3, account, owner):
    with pytest.raises(TransactionFailed):
        send(w3, signed_call(account, owner, RECIPIENT, 2 * ETHER))  # more than the balance
    assert account.functions.nonce().call() == 0


def test_erc1271(account, owner, stranger):
    message_hash = bytes([0xAA]) * 32
    digest = account.functions.messageDigest(message_hash).call()
    check = account.functions.isValidSignature
    good = owner.ecdsa_sign(digest) + owner.pq_sign(digest)
    assert check(message_hash, good).call() == bytes.fromhex("1626ba7e")
    assert check(bytes([0xAB]) * 32, good).call() == bytes.fromhex("ffffffff")
    assert check(message_hash, owner.ecdsa_sign(digest) + stranger.pq_sign(digest)).call() == bytes.fromhex("ffffffff")
    assert check(message_hash, stranger.ecdsa_sign(digest) + owner.pq_sign(digest)).call() == bytes.fromhex("ffffffff")
    assert check(message_hash, b"").call() == bytes.fromhex("ffffffff")
    # An execution digest signature is not accepted as a message signature.
    exec_digest = account.functions.executionDigest(0, RECIPIENT, 1, b"").call()
    assert check(message_hash, owner.ecdsa_sign(exec_digest) + owner.pq_sign(exec_digest)).call() == bytes.fromhex("ffffffff")


def test_zero_keys_rejected(w3, artifacts, owner):
    with pytest.raises(TransactionFailed):
        deploy(w3, artifacts, "HybridAccount", "0x" + "00" * 20, owner.pq_pk)
    with pytest.raises(TransactionFailed):
        deploy(w3, artifacts, "HybridAccount", owner.address, bytes(32))
