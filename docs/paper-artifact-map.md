# Paper-to-artifact map

The manuscript determines the contribution boundary. The model assumptions and archived implementation observations have separate entries.

| Paper section | Artifact | Evidence and scope |
| --- | --- | --- |
| ACP modeling and results (§3.1, §4.1) | [ACP Tamarin](../proofs/acp_tamarin/README.md) | Four finite policy configurations and 64 queries |
| ACP implementation results (§4.1) | [Consumer Validation](../proofs/consumer_validation/README.md) | Historical A/A, D/D and D/A observations under Phase 1 fixtures |
| OTK modeling and results (§3.2, §4.2) | [Consolidated OTK Tamarin](../proofs/otk_transfer/implementation/README.md) | Eight configurations and 121 queries |
| OTK implementation results (§4.2) | [Historical result summary](historical-evidence/implementation-summary.json) | Three historical reference-implementation cases |
| ACT modeling and results (§3.3, §4.3) | [ACT TLC](../proofs/quota_validation/README.md) | Receiver quota safety and finite normal-execution checks |
| ACT implementation results (§4.3) | [Historical concurrency experiment](../proofs/quota_validation/concurrency_scaling/README.md) | Eighteen historical in-memory trials with separate serial controls |
| Original SAGA security baseline (§1) | [ProVerif baseline](../upstream/proverif/) | Original upstream authentication and confidentiality models |

The other ACT configurations cover request interruption, response interruption, send failure, ledger accounting, and structural checks. Their outcomes apply to the specified delivery and accounting abstractions. [Delivery model notes](../proofs/quota_validation/DELIVERY_MODEL.md)