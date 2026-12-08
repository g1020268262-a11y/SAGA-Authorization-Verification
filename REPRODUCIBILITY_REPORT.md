# Phase 2 reproducibility status

**Partial evidence acceptance. No implementation experiment was rerun.** The staging directory retains its existing symbolic verification artifacts and adds a read-only audit of the three pinned historical implementation archives. No target repository commit was created.

| Component | Historical evidence verification | Independent Phase 2 rerun |
| --- | --- | --- |
| Consumer Phase 1 | A/A, D/A and D/D records and artifact hashes checked | Not run |
| OTK implementation | Three scenario records and artifact hashes checked. The local-only MongoDB log was hashed in place | Not run |
| ACT implementation concurrency | All 18 result and event files checked. Historical backend counts recomputed from recorded events | Not run |
| ACT TLC | The completed ten-configuration archive was preserved, including the expected `ReceiverQuotaSafety` counterexample | Not repeated |
| Upstream ProVerif | Original source binding preserved. Registration completed; communication timed out on both attempts | Not repeated |

The 24 reviewed case records contain historical results, artifact digests, and aggregate checks. They contain no runnable replay scripts, raw event streams, or experiment commands. Consumer and OTK terminal statuses are compared with their historical manifests. The ACT backend counts are read independently from the archived events and compared with the separate result and summary records.

Run the integrity check from the staging repository root. It requires no source development checkout.

```bash
sha256sum --check --quiet SHA256SUMS
```

[Phase 2 provenance](EVIDENCE_PROVENANCE.json) · [Reviewed case records](docs/phase2/cases/) · [Historical hash ledger](docs/phase2/historical-artifact-hashes.tsv) · [Local build report](BUILD_REPORT_PHASE2.zh-CN.md)