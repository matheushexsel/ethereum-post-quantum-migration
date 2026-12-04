#!/usr/bin/env python3
"""Regenerate tests/vectors.json: SLH-DSA-SHA2-128s signatures for verifier implementers."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pqeth import slhdsa  # noqa: E402


def main():
    sk, pk = slhdsa.keygen(bytes([1]) * 16, bytes([2]) * 16, bytes([3]) * 16)
    cases = [(b"", b""), (b"hello ethereum", b"test"), (bytes(range(32)), b"eth-pq-hybrid-account-v0")]
    out = []
    for message, ctx in cases:
        sig = slhdsa.sign(message, sk, ctx)
        out.append({"public_key": pk.hex(), "context": ctx.hex(), "message": message.hex(),
                    "signature": sig.hex(), "valid": True})
    bad = bytearray(sig)
    bad[1234] ^= 0x80
    out.append({"public_key": pk.hex(), "context": ctx.hex(), "message": message.hex(),
                "signature": bytes(bad).hex(), "valid": False})
    vectors = {
        "comment": "SLH-DSA-SHA2-128s (FIPS 205), pure variant, deterministic signing. "
                   "Key generated from SK.seed=01*16, SK.prf=02*16, PK.seed=03*16.",
        "secret_key": sk.hex(),
        "signatures": out,
    }
    path = os.path.join(os.path.dirname(__file__), "..", "tests", "vectors.json")
    with open(path, "w") as handle:
        json.dump(vectors, handle, indent=1)
        handle.write("\n")
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    main()
