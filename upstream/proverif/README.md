# Original SAGA ProVerif baseline

These authentication and confidentiality models are part of the original SAGA security analysis. The paper's ACP and OTK analyses use Tamarin, and its ACT analysis uses TLA+ and TLC.

Both ProVerif models and the original Nix configuration (`flake.nix` and `flake.lock`) match the Git blobs at upstream revision `7372111bea150e32cee390a616849316d2780bfc` byte for byte. [Source manifest](SOURCE_MANIFEST.json)

| Model | Recorded ProVerif 2.05 outcome |
| --- | --- |
| `registration.pv` | Run completed. [Run record](evidence/staging-native-20261208/process.json) |
| `agent_communication.pv` | Both attempts timed out. The verification did not complete. [First run](evidence/staging-native-20261208/process.json) · [Retry](evidence/staging-agent-retry-20261208/process.json) |
