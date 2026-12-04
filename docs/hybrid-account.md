# Hybrid account: design, costs and limits

## Rule

`HybridAccount` executes a call only when given two signatures over the same digest:

1. an ECDSA signature on secp256k1 by `ecdsaSigner`, with low `s`;
2. an SLH-DSA-SHA2-128s signature (FIPS 205, pure variant) by `pqPublicKey`, with the context string `eth-pq-hybrid-account-v0`.

Anyone may submit the transaction and pay its gas. The submitter's own key gives them no authority over the account.

## Digests

```
executionDigest = keccak256(abi.encode("execute", chainid, account, nonce, to, value, keccak256(data)))
messageDigest   = keccak256(abi.encode("erc1271", chainid, account, hash))
```

The digest binds a signature to one chain, one account and one nonce. The two prefixes keep a signature made for ERC-1271 from being used to execute a call, and the reverse. The SLH-DSA message is the 32-byte digest.

## Key rotation

`setKeys(address, bytes32)` can only be called by the account itself, so a rotation is an `execute` call authorised by both current keys.

## SLH-DSA verifier

`SlhDsaSha2128sVerifier` follows FIPS 205 Algorithm 20 with parameters n=16, h=63, d=7, h'=9, a=12, k=14, w=16. It recomputes the FORS public key, then walks seven XMSS layers. Every tweakable hash is one call to the SHA-256 precompile over `PK.seed || 48 zero bytes || 22-byte address || data`.

Correctness is checked three ways: against signatures from the Python implementation in this repository, against signatures from the independent `slh-dsa` package, and by rejecting a modified byte in each part of the signature.

## Measured gas

| | Gas |
|---|---:|
| Verification transaction, total | 990,989 |
| of which intrinsic | 21,000 |
| of which calldata (8,164 bytes) | 127,108 |
| of which execution | 842,881 |
| `execute` sending ETH, first use | 1,107,591 |

py-evm with Prague rules, solc 0.8.28, optimizer on, IR pipeline. Reproduce with `pytest -q`; the test suite asserts the verification stays between 700,000 and 1,200,000 gas.

At 1 gwei and 3,000 USD per ETH, 1.1 million gas is about 3.30 USD. That is tolerable for a cold account that moves funds rarely and too much for everyday use, which is the argument for a precompile in [suggestions](suggestions.md).

## Limits

- Unaudited. The assembly in the verifier needs independent review.
- No ERC-4337 `validateUserOp` and no EIP-8141 frame support.
- No recovery if either key is lost; both are needed for everything, including rotation.
- The account cannot protect against failures of the chain's consensus, of bridges, or of token issuers.
- One algorithm pair only. [Suggestion 3](suggestions.md) describes committing to several.
