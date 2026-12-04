# Suggestions

Six suggestions from outside the Ethereum development process. Each states the reasoning and the strongest objection we can see. They are offered as input, not as claims that the people doing the work have missed something.

## 1. Make hybrid authorisation the default during the transition

**Suggestion.** Wallets that adopt a post-quantum scheme should keep requiring the ECDSA signature as well until the new scheme has years of deployment behind it.

**Why.** Post-quantum implementations are young, and reports say the mathematics behind lattice schemes is under active AI-assisted study. Requiring both signatures means a flaw in the new scheme leaves the account as safe as it is today. The extra cost is one `ecrecover`, about 3,000 gas.

**Objection.** It keeps secp256k1 code and keys alive longer and complicates the user's backup. Once elliptic curves are known to be broken the ECDSA half adds nothing.

**Code.** [`contracts/HybridAccount.sol`](../contracts/HybridAccount.sol).

## 2. Add a precompile for standard SLH-DSA, not only for lattice schemes

**Suggestion.** Alongside the ML-DSA and Falcon precompile drafts, specify one for FIPS 205 SLH-DSA verification with at least the SHA2-128s parameter set.

**Why.** We measured the unmodified standard at about 843,000 gas of execution in Solidity, almost all of it roughly 2,100 calls to the SHA-256 precompile. A native implementation does the same work in well under a millisecond. Without a precompile, the cheap options on Ethereum are either lattice schemes or hash-based variants with custom parameters. Custom variants are sound engineering, but hardware wallets and hardware security modules are being built for the FIPS parameter sets, and institutions with compliance requirements will ask for those. A precompile keeps the most conservative standard affordable.

**Objection.** The signature is 7,856 bytes, so calldata alone costs about 127,000 gas per use, and more under a calldata floor. Precompiles are a permanent maintenance burden, and the compact hash-based scheme planned for wallets may make this unnecessary.

**Code.** [`contracts/SlhDsaSha2128sVerifier.sol`](../contracts/SlhDsaSha2128sVerifier.sol), measurements in [hybrid-account.md](hybrid-account.md).

## 3. Let accounts commit to more than one algorithm at enrolment

**Suggestion.** An account's post-quantum credential should be able to commit to several keys under different algorithms, for example as a Merkle root, with any one of them sufficient together with policy the account chooses.

**Why.** If one family weakens, the owner switches to a key they committed to earlier, without a new enrolment transaction. That matters because enrolment is the moment of greatest risk (see suggestion 4).

**Objection.** More key material for users to back up, and more code in the verification path. Account abstraction already lets an account change its own rules, so this can be done by wallets without a protocol change.

**Code.** The sister project implements this structure for Dogecoin outputs: [P2QH leaves](https://github.com/matheushexsel/dogecoin-post-quantum-migration/blob/main/docs/spec.md).

## 4. Keep enrolment transactions out of the public mempool

**Suggestion.** Wallets should submit the transaction that enrols a post-quantum key through a private channel or a commit-then-reveal sequence, and say so in their interface.

**Why.** The enrolment is signed with the old key. Research reports a median public mempool wait of 19 minutes for such transactions. An attacker able to extract a key in that time can replace the enrolment. Private submission shortens the window to the builder's own exposure; commit-reveal removes the public key from view until the commitment is buried.

**Objection.** Private channels add trust in builders and relays. Commit-reveal costs two transactions. Neither helps accounts whose key is already public, which is most of them; for those, only a seed proof of the kind in EIP-8425 helps.

## 5. Count admin keys and dependencies as exposure

**Suggestion.** Tools and audits that report an address as "migrated" should also report the keys that can upgrade, pause or mint the assets it holds.

**Why.** A user in a perfect post-quantum account holding a token whose issuer key is an exposed EOA has not escaped the risk. Token issuers, bridges and rollup councils are fewer and easier to migrate than millions of users, and their migration protects everyone downstream.

**Objection.** Control structures vary too much for one tool to read them all; this needs per-protocol work.

**Code.** [`pqeth/exposure.py`](../pqeth/exposure.py) covers EOAs, delegated EOAs and Safe owners only.

## 6. Prefer stateless schemes for user-held keys

**Suggestion.** Wallets for ordinary users should prefer stateless hash-based schemes, or have the account contract enforce one-time use on-chain.

**Why.** Several available vaults use one-time signatures because they are cheap to verify. Signing twice with a one-time key reveals it, and restoring a wallet from an old backup is an easy way to do that. When the contract tracks the key index, as rotating-key designs do, the hazard is contained; where it is left to the wallet software, it is not.

**Objection.** Stateless signatures are several times larger, which is the cost this repository measures.
