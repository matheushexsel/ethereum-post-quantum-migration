# Threat model: what a quantum attacker can do to Ethereum

## Where Ethereum uses breakable cryptography

| Layer | Primitive | Public key visible? | Broken by Shor's algorithm? |
|---|---|---|---|
| User accounts (EOAs) | ECDSA on secp256k1 | After the first transaction, recoverable from its signature | Yes |
| Validators | BLS12-381 signatures | Always, registered at deposit | Yes |
| Data availability | KZG commitments | Trusted setup is public | Yes |
| Addresses, state trie, transaction hashes | Keccak-256 | n/a | No. Grover gives a quadratic speed-up only. |
| Many applications | Pairing-based SNARKs, ECDSA admin keys, bridge signer sets | Varies | Yes |

## Who is exposed

- **Any account that has sent a transaction.** Unlike Bitcoin, Ethereum reuses one address for everything, so almost every active account is in this group.
- **Accounts that never sent a transaction** are protected by the address hash, unless they signed an off-chain message (a permit, an exchange order, a login), which reveals the key just as well and leaves no on-chain trace.
- **EIP-7702 delegated accounts.** The delegation adds code to the account, but the original key can still sign anything.
- **Smart accounts and multisigs** are as exposed as the keys that control them. A two-of-three Safe is broken when two owner keys are.
- **Contracts with admin keys.** An upgrade, pause or mint key that is an exposed EOA puts every holder of that token or user of that protocol at risk, however careful they were with their own keys.
- **Assets that depend on other systems**: bridged tokens, rollups governed by security councils, liquid staking.

## Two attacks, as on other chains

**At rest.** The key is already public and the attacker has as long as they need.

**In flight.** A transaction that enrols a new post-quantum key is itself signed with the old key and waits in the public mempool. One recent preprint measured a median wait of 19 minutes for such transactions, longer than some estimates of how fast a capable machine could extract a key ([sources](sources.md)). An attacker who wins that race replaces the enrolment with their own.

## What the December 2026 advisory changes

It did not announce a break. It changes the planning assumption in two ways. Timelines based on hardware progress alone are less reliable when AI systems are finding better algorithms. And reports that some of the new research concerns the mathematics behind lattice schemes are a reason not to depend on one family of post-quantum assumptions, even though no practical attack on the NIST standards has been published.

## Consequences for design

1. Combine old and new signatures during the transition, so a flaw in a young scheme cannot make an account weaker than it is today.
2. Keep a hash-based option available, because its security rests only on the hash function.
3. Let accounts change algorithms without a new race in the mempool each time.
4. Treat admin keys and dependencies as part of an account's exposure, not only the account's own key.
