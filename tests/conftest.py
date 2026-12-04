import json
import os
import subprocess

import pytest
from eth_keys import keys
from eth_tester import EthereumTester, PyEVMBackend
from web3 import EthereumTesterProvider, Web3

from pqeth import slhdsa

ROOT = os.path.join(os.path.dirname(__file__), "..")
CONTEXT = b"eth-pq-hybrid-account-v0"


@pytest.fixture(scope="session")
def artifacts():
    path = os.path.join(ROOT, "build", "contracts.json")
    if not os.path.exists(path):
        subprocess.run(["node", "scripts/compile.js"], cwd=ROOT, check=True)
    with open(path) as handle:
        return json.load(handle)


@pytest.fixture(scope="session")
def w3():
    return Web3(EthereumTesterProvider(EthereumTester(PyEVMBackend())))


def deploy(w3, artifacts, name, *args, value=0):
    art = artifacts[name]
    factory = w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"])
    tx = factory.constructor(*args).transact({"from": w3.eth.accounts[0], "value": value})
    receipt = w3.eth.get_transaction_receipt(tx)
    return w3.eth.contract(address=receipt.contractAddress, abi=art["abi"])


@pytest.fixture(scope="session")
def harness(w3, artifacts):
    return deploy(w3, artifacts, "VerifierHarness")


class Signer:
    """An ECDSA key and an SLH-DSA key, as a hybrid account owner would hold."""

    def __init__(self, tag):
        self.ecdsa = keys.PrivateKey(bytes([tag]) * 32)
        self.address = self.ecdsa.public_key.to_checksum_address()
        self.pq_sk, self.pq_pk = slhdsa.keygen(bytes([tag]) * 16, bytes([tag + 1]) * 16, bytes([tag + 2]) * 16)

    def ecdsa_sign(self, digest):
        sig = self.ecdsa.sign_msg_hash(digest)
        return sig.r.to_bytes(32, "big") + sig.s.to_bytes(32, "big") + bytes([sig.v + 27])

    def pq_sign(self, digest):
        return slhdsa.sign(digest, self.pq_sk, CONTEXT)


@pytest.fixture(scope="session")
def owner():
    return Signer(0x11)


@pytest.fixture(scope="session")
def stranger():
    return Signer(0x51)
