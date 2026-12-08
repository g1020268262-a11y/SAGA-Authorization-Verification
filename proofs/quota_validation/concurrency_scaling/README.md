# Historical ACT implementation concurrency experiment

The historical run `20261205T142643689128Z` contains 18 implementation trials under local in-memory transport. Each group of 2, 4 and 8 connections has three parallel trials and three serial controls. The measured counts shown below are the recorded outcomes.

| Connections | Parallel backend calls | Serial backend calls | Repeats per mode |
| ---: | ---: | ---: | ---: |
| 2 | 51 | 50 | 3 |
| 4 | 53 | 50 | 3 |
| 8 | 57 | 50 | 3 |

The model's admission counter and the implementation experiment's backend call counts are distinct measurements. The historical implementation used in-memory fixtures. No network TLS claim follows from these trials. See the [historical result bindings](../../../docs/historical-evidence/implementation-summary.json) and the [audit summary](AUDIT.md).