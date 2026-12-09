# SAGA Authorization Verification

This repository accompanies the study of authorization in the Security Architecture for Governing Agentic Systems (SAGA). It covers contact-policy matching (ACP), one-time key (OTK) issuance and use, and concurrent access control token (ACT) quotas. ACP and OTK are modeled in Tamarin. ACT is modeled in TLA+ and checked with TLC.

## Formal verification

| Component | Tool | Verification scope |
| --- | --- | --- |
| ACP | Tamarin | 4 configurations, 64 queries |
| OTK | Tamarin | 8 configurations, 121 queries |
| ACT | TLC | 10 configurations |

All ACP and OTK queries reached terminal outcomes. These outcomes include counterexamples to universal properties and unreachable existential claims. Expected counterexamples, including the ACT `ReceiverQuotaSafety` violation, are part of the reported results. [Formal audit](docs/validation/formal-audit.json)

## Reproducibility

The ACP and OTK Tamarin models and all ten ACT TLC configurations can be rerun from this repository without the research checkout. The repository includes a fixed snapshot of the SAGA reference implementation. The implementation results are historical observations with per-case provenance. Complete implementation experiment runners are outside the scope of this distribution. [Reproducibility report](REPRODUCIBILITY_REPORT.md) · [Evidence provenance](EVIDENCE_PROVENANCE.json) · [Historical cases](docs/phase2/cases/) · [Implementation summary](docs/historical-evidence/implementation-summary.json) · [Paper-to-artifact map](docs/paper-artifact-map.md)

### Run the formal checks

Run from the repository root with Python 3. Use Tamarin 1.12.0, Maude 3.5.1 and Graphviz on PATH for the Tamarin checks. Choose a new output directory for each run.

```bash
python3 -B -m unittest discover -s proofs/acp_tamarin -p test_models.py
python3 -B proofs/acp_tamarin/run_model.py --output proofs/acp_tamarin/evidence/native-recheck --timeout 240
python3 -B proofs/otk_transfer/implementation/verify_model.py \
  --model proofs/otk_transfer/implementation/saga_otk_source.spthy \
  --output proofs/otk_transfer/implementation/evidence/native-recheck --timeout 180
```

On Windows, the TLC bootstrap installs the pinned TLC 1.7.4 and Java 21 toolchain in a local runtime directory and verifies the download hashes.

```powershell
./proofs/quota_validation/bootstrap.ps1
python -B proofs/quota_validation/run_delivery_tlc.py --output proofs/quota_validation/evidence/native-recheck
```

Use `python3 -B tools/check_formal_results.py` to check the archived formal runs against their evidence and expected outcomes.

## Original SAGA security baseline

The ProVerif models are upstream SAGA authentication and confidentiality analyses. The two model files and both Nix files match the fixed upstream revision byte for byte. The registration model run completed in ProVerif 2.05. Both communication-model attempts timed out, leaving its verification incomplete. [ProVerif baseline](upstream/proverif/README.md) · [Registration and first communication run](upstream/proverif/evidence/staging-native-20261208/process.json) · [Communication retry](upstream/proverif/evidence/staging-agent-retry-20261208/process.json)

The baseline commands are `proverif upstream/proverif/registration.pv` and `proverif upstream/proverif/agent_communication.pv`.

## Repository layout

- `proofs/acp_tamarin/` and `proofs/shared/` contain the policy model, fixed matcher observations, policy evaluator and provenance checks.
- `proofs/consumer_validation/` documents the historical ACP implementation observations and contains shared fixture source.
- `proofs/otk_transfer/implementation/` contains the unified OTK model, runner and evidence.
- `proofs/quota_validation/` contains the TLA+ model, ten configurations and TLC evidence. Use its [TLC overview](proofs/quota_validation/README.md) for navigation. The verification archive preserves the input README as a snapshot.
- `reference/` and `upstream/proverif/` contain pinned reference source and upstream baseline files. `docs/` indexes the paper claims and their evidence.

## Model boundaries and provenance

ACP uses a finite policy grammar, fixed identities, ideal authenticated channels and frozen matcher observations. OTK bounds issuance, models ideal authenticated endpoints and observes the first application per ACT. The ACT concurrency model counts receiver admissions over finite connection and quota states. Message delivery, request interruption, response interruption and dual-ledger quota accounting are supplementary analyses. Their outcomes apply to the corresponding modeled abstractions.

The reference source and baseline files come from [gsiros/saga](https://github.com/gsiros/saga) at `7372111bea150e32cee390a616849316d2780bfc`. The research source revision is `d9600cb7fe62d56b59d0d207e975cb5c9f867371`. [Source manifest](reference/SOURCE_MANIFEST.json) · [Notice](NOTICE) · [Apache License 2.0](LICENSE)
