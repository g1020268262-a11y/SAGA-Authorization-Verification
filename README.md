# SAGA Authorization Verification

This staging artifact accompanies the analysis of authorization in the Security Architecture for Governing Agentic Systems (SAGA). It collects the symbolic models used to study contact-policy matching (ACP), one-time key issuance and use (OTK), and concurrent access control token quotas (ACT). Source selection is fixed at research commit `d9600cb7fe62d56b59d0d207e975cb5c9f867371`.

## Scope and results

| Study | Model tool | Staging verification |
| --- | --- | --- |
| Contact-policy matching | Tamarin 1.12.0, Maude 3.5.1 | Four configurations, 64 terminal queries |
| OTK issuance and use | Tamarin 1.12.0, Maude 3.5.1 | Eight configurations, 121 terminal queries |
| ACT quotas and delivery | TLC 1.7.4, Java 21 | Ten configurations and ten matching historical outcomes |
| Original SAGA security baseline | ProVerif 2.05 | Four upstream files verified byte for byte. See the baseline run records. |

The reference-implementation tables are historical observations. The local staging validation covers symbolic models, evidence checks and provenance. [Historical implementation summaries](docs/historical-evidence/implementation-summary.json) · [Independent formal audit](docs/validation/formal-audit.json)

## Repository layout

- `proofs/acp_tamarin/` contains the ACP model, configuration inputs, frozen matcher observations and native verification.
- `proofs/consumer_validation/` describes the historical Phase 1 series and contains shared fixture source.
- `proofs/otk_transfer/implementation/` contains the consolidated OTK model, native verifier and evidence.
- `proofs/quota_validation/` contains the TLA+ model, ten configurations, TLC runner and notes on the historical concurrency experiment.
- `proofs/shared/` contains the pure policy evaluator and local provenance checks.
- `reference/` contains 31 pinned upstream source files. `upstream/proverif/` contains the original ProVerif baseline and its Nix metadata.
- `docs/` contains the paper map, validation records and historical summaries.

## Reproduce symbolic checks

Run the commands from the artifact root. Use Python 3 with Tamarin 1.12.0, Maude 3.5.1 and Graphviz on PATH in the Tamarin environment. Use a new output directory for each run.

```bash
python3 -B -m unittest discover -s proofs/acp_tamarin -p test_models.py
python3 -B proofs/acp_tamarin/run_model.py --output proofs/acp_tamarin/evidence/native-recheck --timeout 240
python3 -B proofs/otk_transfer/implementation/verify_model.py \
  --model proofs/otk_transfer/implementation/saga_otk_source.spthy \
  --output proofs/otk_transfer/implementation/evidence/native-recheck --timeout 180
```

On Windows, the TLC bootstrap downloads Java and TLC into the model directory's local runtime folder and checks the published hashes.

```powershell
./proofs/quota_validation/bootstrap.ps1
python -B proofs/quota_validation/run_delivery_tlc.py --output proofs/quota_validation/evidence/native-recheck
```

With ProVerif installed, run `proverif upstream/proverif/registration.pv` and `proverif upstream/proverif/agent_communication.pv`. These two models cover the upstream authentication and confidentiality baseline. ACP, OTK and ACT use the study models above.

The independent checker verifies the retained staging runs with `python3 -B tools/check_formal_results.py`. A terminal `falsified` universal claim has a counterexample. A terminal `falsified` existential claim is unreachable in its modeled configuration. Both count as completed checks. Each reviewed archive links its derived files to the original SHA-256.

## Model boundaries and provenance

ACP uses a finite policy grammar, fixed identities, ideal authenticated channels and frozen policy observations. OTK uses bounded issuance, ideal authenticated endpoints and observes the first application per ACT. ACT uses finite connection, quota and message-delivery states. The concurrency invariant counts receiver admission steps in the model. Additional interruption and accounting configurations are documented separately. [Paper-to-artifact map](docs/paper-artifact-map.md)

The fixed reference source and original ProVerif files come from [gsiros/saga](https://github.com/gsiros/saga) at `7372111bea150e32cee390a616849316d2780bfc`. [Source manifest](reference/SOURCE_MANIFEST.json) · [Notice](NOTICE) · [Apache License 2.0](LICENSE)