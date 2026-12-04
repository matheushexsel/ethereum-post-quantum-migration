# FAQ: Ethereum and quantum computing

## Is Ethereum quantum safe?

Not yet. Accounts sign with ECDSA on secp256k1 and validators with BLS, and a sufficiently large quantum computer could break both. No such machine is publicly known to exist. Ethereum has a published roadmap to replace both.

## Is my ETH at risk today?

There is no public evidence of any key being broken by a quantum computer. The risk is about the coming years, and about how long migration takes.

## Is my address exposed?

If the address has ever sent a transaction, its public key can be recovered from the chain. If it has only received, the key is hidden behind a hash, unless you signed an off-chain message with it. [`tools/eth_exposure.py`](../tools/eth_exposure.py) reports the on-chain part.

## What did the NSA say in December 2026?

According to press reports, it urged faster adoption of post-quantum cryptography after AI companies disclosed new findings, said there was no immediate or widespread threat, and named no broken algorithm. See [sources](sources.md).

## What is Ethereum doing about it?

Native account abstraction so accounts can choose their own signature scheme, hash-based signatures for validators, precompiles for post-quantum verification, and a draft mechanism to freeze and recover legacy accounts. See [landscape](landscape.md).

## Can I use a quantum-resistant wallet on Ethereum now?

Opt-in smart accounts with post-quantum verification exist, most of them unaudited. They protect what the account holds, not the network or the assets' issuers.

## What is a hybrid account?

One that needs both a classical and a post-quantum signature. An attacker has to break both schemes. See [hybrid-account.md](hybrid-account.md).

## How much does a post-quantum signature cost on Ethereum?

We measured about 991,000 gas to verify the unmodified NIST hash-based standard (SLH-DSA-SHA2-128s) in Solidity. Variants tuned for the EVM are reported at roughly 94,000 to 190,000 gas. Native precompiles would cost far less.

## What is SLH-DSA?

The stateless hash-based signature standard published by NIST as FIPS 205, formerly SPHINCS+. Its security depends only on hash functions.

## Who wrote this, and is it official?

It is an independent contribution, not an Ethereum Foundation document. It was written with AI assistance and needs expert review.
