# Sources and confidence levels

Written December 4, 2026. Primary documents could not be opened while drafting, so most claims about the advisory and the roadmap rest on search results and secondary reporting. Verify before quoting.

## The December 2026 advisory

| Claim | Confidence | Source |
|---|---|---|
| NSA urged faster post-quantum migration on December 2, 2026, citing AI company disclosures | Reported consistently | [The Hacker News](https://thehackernews.com/2026/12/nsa-urges-immediate-post-quantum.html), [CNBC](https://www.cnbc.com/2026/12/02/nsa-post-quantum-cryptography-ai-risk.html), [CSO Online](https://www.csoonline.com/article/4256210/nsa-urges-immediate-post-quantum-shift-after-ai-labs-report-cryptography-breakthroughs.html) |
| No immediate or widespread threat; affected algorithms not named | Reported | Same, and [Al Jazeera](https://www.aljazeera.com/news/2026/12/4/tech-giants-sound-alarm-over-encryption-tech-what-you-need-to-know) |
| Some of the research concerns mathematics behind lattice schemes, with no practical attack on standardised algorithms | Secondary reporting, details undisclosed | Press coverage above |

## Ethereum roadmap

| Claim | Confidence | Source |
|---|---|---|
| EIP-8141 is the planned path to signature agility, considered for Hegotá | Stated on ethereum.org; scheduling status reported inconsistently | [ethereum.org](https://ethereum.org/roadmap/security/quantum-resistance/), [Etherspot](https://etherspot.io/blog/eip-8141-advances-toward-hegota-inclusion-a-composable-take-on-native-aa-glamsterdam-repricing-tests-compatibility-a-post-quantum-path-for-ecrecover/), [eip8141.io](https://eip8141.io/pq-roadmap) |
| EIP-8051 and EIP-8052 are unscheduled precompile drafts | Secondary | [arXiv 2609.24689](https://arxiv.org/pdf/2609.24689), [eip8141.io](https://eip8141.io/pq-roadmap) |
| EIP-8425 specifies a freeze and seed-proof recovery, with no native verifier yet | Draft EIP | [EIP-8425](https://eips.ethereum.org/EIPS/eip-8425) |
| Layer 1 target of December 2029, later reported as 2028 or end of 2027 | Conflicting secondary reports | [Observatorio Blockchain](https://observatorioblockchain.com/en/ethereum/ethereum-plan-post-cuantico-2028/), [Crypto Briefing](https://cryptobriefing.com/ethereum-pqai-eip-8141-leansphincs-wallet/) |
| Opt-in post-quantum accounts for about 0.07 USD via Kohaku | Vendor blog | [Etherspot](https://etherspot.io/blog/post-quantum-accounts-for-0-07-with-kohaku-gasless-ai-agent-payments-tokenized-treasury-on-ethereum/) |

## Research and existing implementations

| Claim | Confidence | Source |
|---|---|---|
| Median public mempool wait of 19.1 minutes for enrolment; seed proof of about 190 kB | Preprint, not peer reviewed | [arXiv 2611.25663](https://arxiv.org/abs/2611.25663) |
| Vitalik Buterin's 2024 emergency hard-fork plan | Widely cited | [Ethereum Research](https://ethresear.ch/t/how-to-hard-fork-to-save-most-users-funds-in-a-quantum-emergency/18901) |
| EVM-optimised hash-based variants at roughly 94,000 to 190,000 gas | Project-reported | [Ethereum Research: SPHINCS-](https://ethresear.ch/t/sphincs-minus-efficient-stateless-post-quantum-signature-verification-on-the-evm/25165), [lfglabs-dev/SPHINCS-](https://github.com/lfglabs-dev/SPHINCS-) |
| Other hash-based accounts and modules | Project repositories | [bcnmy/pq-nexus-demo](https://github.com/bcnmy/pq-nexus-demo), [RivaLabs-Core/Ephemeral-Keys-Protocol](https://github.com/RivaLabs-Core/Ephemeral-Keys-Protocol), [regitxx/qvault](https://github.com/regitxx/qvault) |

## Standards

- [FIPS 205, SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final)
- [FIPS 204, ML-DSA](https://csrc.nist.gov/pubs/fips/204/final)

## Our own measurements

Gas figures in this repository come from the test suite on py-evm with Prague rules. They are reproducible with `pytest -q` and have not been confirmed on a public testnet.
