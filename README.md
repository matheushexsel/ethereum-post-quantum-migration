# Ethereum Post-Quantum Migration: review, suggestions and reference code

**An independent look at Ethereum's move to quantum-resistant cryptography, with working code: a FIPS 205 SLH-DSA signature verifier in Solidity, a hybrid ECDSA + post-quantum smart account, an address exposure checker, and measured gas costs.**

> **Status: unofficial community contribution.** Not affiliated with, endorsed by, or reviewed by the Ethereum Foundation or any client team. Ethereum already has an official post-quantum roadmap; this repository comments on it and adds code and measurements. It was drafted with AI assistance and has not been audited. Do not use the contracts with real funds. Nothing here is financial advice.

🇧🇷 [Leia em português](README.pt-BR.md)

## Why this exists

On December 2, 2026 the US National Security Agency urged faster adoption of post-quantum cryptography, citing discoveries disclosed by frontier AI companies. According to press reports it named no broken algorithm and described no immediate threat ([sources](docs/sources.md)).

Every Ethereum account that has ever sent a transaction has its secp256k1 public key on-chain, and validators sign with BLS keys that are public by design. A large quantum computer running Shor's algorithm would break both. Ethereum's developers are working on this: account abstraction through EIP-8141, a hash-based replacement for validator signatures, and a draft recovery mechanism in EIP-8425. The work is real and ahead of most chains.

This repository does three things the roadmap documents do not:

1. **Measures the conservative option.** It implements the NIST-standard, stateless, hash-based signature (SLH-DSA-SHA2-128s) as a Solidity verifier and reports what it costs on today's EVM.
2. **Shows a hybrid account end to end.** A smart account that needs an ECDSA signature and an SLH-DSA signature for every action, with tests for each way it should fail.
3. **Writes down suggestions** from an outside reader, each with its reasoning and its weak points.

## Measured results

| Operation | Gas | Notes |
|---|---:|---|
| SLH-DSA-SHA2-128s verification, whole transaction | 990,989 | 21,000 intrinsic + 127,108 calldata + 842,881 execution |
| Hybrid account: ETH transfer with both signatures | 1,107,591 | First use of the account, so it includes first-write storage costs |
| Signature size | 7,856 bytes | Public key is 32 bytes |

Measured on py-evm (Prague rules), solc 0.8.28 with the optimizer and IR pipeline. About 2,100 calls to the SHA-256 precompile dominate the execution cost.

For comparison, published EVM-optimised variants of the same scheme report roughly 94,000 to 190,000 gas by changing the hash function and parameters. They are much cheaper, and they are not the FIPS 205 parameter sets that hardware security modules and hardware wallets are being built to produce. That trade-off is the subject of [suggestion 2](docs/suggestions.md).

## What is in the repository

| Path | What it is |
|---|---|
| [`contracts/SlhDsaSha2128sVerifier.sol`](contracts/SlhDsaSha2128sVerifier.sol) | FIPS 205 SLH-DSA-SHA2-128s verification as a Solidity library |
| [`contracts/HybridAccount.sol`](contracts/HybridAccount.sol) | Smart account requiring ECDSA and SLH-DSA, with key rotation and ERC-1271 |
| [`pqeth/slhdsa.py`](pqeth/slhdsa.py) | Pure Python SLH-DSA-SHA2-128s, byte-identical to an independent implementation; used to sign in tests |
| [`pqeth/exposure.py`](pqeth/exposure.py), [`tools/eth_exposure.py`](tools/eth_exposure.py) | Reports whether an address, or the owners of a Safe, have revealed their public keys |
| [`tests/`](tests) | 32 tests run against a local EVM, plus [signature test vectors](tests/vectors.json) |

## Documents

- [Threat model: what a quantum attacker can do to Ethereum](docs/threat-model.md)
- [Landscape: what Ethereum is already doing](docs/landscape.md)
- [Suggestions](docs/suggestions.md)
- [Hybrid account: design, costs and limits](docs/hybrid-account.md)
- [FAQ: is Ethereum quantum safe?](docs/faq.md)
- [Sources and confidence levels](docs/sources.md)

## Run it

```bash
npm install
```

```bash
npm run compile
```

```bash
pip install -e ".[test]"
```

```bash
pytest -q
```

Check addresses against your own node or RPC provider:

```bash
python3 tools/eth_exposure.py --rpc https://your-rpc-endpoint 0xYourAddress
```

## Limits

- The contracts are unaudited research code.
- The account is not integrated with ERC-4337 or EIP-8141; it exposes a plain `execute` function that any relayer can call.
- A hybrid account protects the assets it holds. It does not protect against an attack on Ethereum's consensus, on a bridge, or on a token issuer's admin key.
- The exposure checker's logic is tested against a simulated node; it has not yet been run against a live endpoint by the authors.
- The Python signer is not constant-time.

## Related

- [Dogecoin post-quantum migration proposal](https://github.com/matheushexsel/dogecoin-post-quantum-migration), the sister project that uses the same hybrid design at the consensus layer.

## Contributing

Corrections are welcome, especially from people working on the EIPs discussed here. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Text: [CC BY 4.0](LICENSE). Code: MIT.

---

Keywords: Ethereum quantum resistant, Ethereum post-quantum cryptography, is Ethereum quantum safe, SLH-DSA Solidity verifier, SPHINCS+ EVM gas cost, FIPS 205 smart contract, hybrid ECDSA post-quantum smart account, quantum-safe Ethereum wallet, EIP-8141 post-quantum, EIP-8425, Q-Day Ethereum, NSA post-quantum advisory 2026.
