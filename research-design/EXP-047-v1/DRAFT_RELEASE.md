# Original draft freeze and formal repeat

The standalone actual Hydra probe was locally hash-frozen before scoring
(`PLAN.md` and `run.py`, see `design.sha256`), and those hashes were checked
afterward. The Git source object `cbeb7fee45a41172a189e12de38a495a4a9baff0`
was created after the first actual run and before the root's fresh actual
repeat. This does not independently authenticate the timing of the first freeze.

The original draft README, design and manifest are preserved unchanged.
`manifest.sha256` refers to the separate draft's original results paths; the
identical bytes were copied into the immutable formal bundle with explicit names:

| Original draft result | Formal bundle |
| --- | --- |
| results/decisions.jsonl | ../../experiments/EXP-047-v1/authority-decisions.jsonl |
| results/metrics.json | ../../experiments/EXP-047-v1/upstream-metrics.json |
| results/raw-http.jsonl | ../../experiments/EXP-047-v1/raw-http.jsonl |
| results/runtime.json | ../../experiments/EXP-047-v1/runtime.json |

Both actual repeats agreed on the eight paired cases. The repeat additionally
records measured outer monotonic elapsed time; no exact elapsed time was
invented for the first. Saved token bytes remain redacted; the live HTTP
responses are auditable and static signatures are revalidated by a fresh run.

Audit both recorded runs: `python tools/authority_introspection_evidence.py experiments/EXP-047-v1`.
See the formal case and versioned manifest. No real effects or independent firm.
