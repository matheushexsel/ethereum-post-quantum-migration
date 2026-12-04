# Landscape: what Ethereum is already doing

A reader's summary as of December 4, 2026. This area changes weekly and several items below come from secondary reporting; [sources](sources.md) lists the confidence of each. Check the primary documents before relying on any date.

## Protocol work

| Item | What it does | Reported status |
|---|---|---|
| EIP-8141, frame transactions | Native account abstraction. An account's own code decides how a transaction is authorised, so it can adopt a post-quantum scheme without a protocol-wide switch. | Draft, reported as scheduled or close to scheduled for the Hegotá upgrade. Reports differ on whether inclusion is final. |
| Post-quantum signature precompiles (EIP-8051 for ML-DSA, EIP-8052 for Falcon) | Cheap native verification of lattice signatures | Drafts, not scheduled |
| Hash-based validator signatures (leanXMSS / leanSig) | Replaces BLS for validators, with aggregation through a proof system | Research and prototyping |
| EIP-8425, quantum freeze and account recovery | Freezes legacy accounts at a cutoff and lets owners recover with a proof of seed knowledge | Draft; needs a hard fork and a native verifier that does not exist yet |
| Foundation target for layer 1 | Execution, consensus and data layers | Reported as December 2029, with later reports of mid-2028 or end of 2027. Not confirmed against a primary source. |

## Research

- **Vitalik Buterin's 2024 emergency plan:** after a detected attack, roll back, disable ordinary account transactions and let owners prove knowledge of their seed with a STARK.
- **"Correctable Enrollment and One-Transaction Seed Proofs" (preprint, November 2026):** argues for migrating before an emergency. Owners enrol a post-quantum key with their old key, and a seed proof can correct a hijacked enrolment until a deadline. Reports a seed proof of about 190 kB.

## Tools available to users today

- Opt-in post-quantum accounts through the Foundation's Kohaku work, reported at a few cents to activate.
- Several open-source ERC-4337 accounts and validator modules using hash-based signatures, most with one-time or few-time keys or EVM-optimised parameters, most unaudited.
- A wallet based on a compact hash-based scheme has been described by Vitalik Buterin as the expected path for most users. No release date found.

## What looked missing to an outside reader

These are the gaps this repository tries to help with. Some may already be covered by work we did not find.

1. A measured cost for the unmodified NIST hash-based standard on the EVM. Published numbers are for optimised variants.
2. A hybrid account that requires both signatures, with tests, as a small readable reference.
3. A precompile proposal for standard SLH-DSA verification alongside the lattice ones.
4. Simple tooling for an organisation to see which of its own addresses and multisig owners are exposed.
