# ACT quota and delivery model

The paper's concurrency analysis uses `SagaQuotaDelivery.tla` and `delivery_configs/concurrent_race.cfg` to check `ReceiverQuotaSafety`. TLC reports this invariant violation under the finite concurrent configuration. `normal_single.cfg` gives a normal single-connection control. These outcomes concern request admission in the symbolic state model.

The remaining cases extend the formal evidence to request interruption and accounting, response interruption, send failure, witness reachability, and mixed structural behavior. Quiescent agreement and request-consumption properties are candidate dual-ledger accounting invariants. Keep their outcomes separate from the paper's receiver quota claim.

All ten configurations were checked with TLC 1.7.4. The independent checker compared the configurations, model bytes and observed outcomes with the historical run. The runner now verifies fixed local reference files using their SHA-256 and Git blob identifiers. [Model notes](DELIVERY_MODEL.md) · [Fresh TLC evidence](evidence/staging-native-20261208-privacy-reviewed/) · [Reviewed historical TLC evidence](evidence/delivery-20261024T150331844425Z-reviewed/)