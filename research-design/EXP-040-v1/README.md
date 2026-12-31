# Standards-backed follow-up (preliminary, not a versioned formal case yet)

Two **executed** follow-up checks of EXP-038 are available. This is a retrospective independent implementation check of the captured call/return histories, not new execution. The two-client TLA+ model is a bounded abstraction, not a proof of arbitrary code or separate business operators.

- Porcupine v1.3.1: 204/204 legacy histories violate the sequential contract model and 204/204 hardened histories satisfy it. Inspect [legacy visualization](results/legacy-fixture.html), [hardened visualization](results/closed-kernel.html), [all machine-readable results](results/history-results.json). The checker uses actual request/response timestamps and observed HTTP statuses with grant hashes; not a prewritten answer. Source: https://github.com/anishathalye/porcupine/tree/v1.3.1
- TLA+ TLC: finite safe model exhausted five distinct states without a counterexample. Legacy model found separate invariant violations for duplicate acceptance and unauthorized effects; see the [safe log](results/Safe.log), [commitment counterexample](results/LegacyCommit.log), [effect counterexample](results/LegacyEffect.log). Actual downloaded upstream TLC jar SHA-256: `31fe0a81bb10c68f42b1a3fbfb9b3134122e866bfe6191869291b4d41a55191c`; it reported build version 2026.12.31.144741. Download URL https://github.com/tlaplus/tlaplus/releases/download/v1.8.0/tla2tools.jar ; JDK 21. The build label is recorded as observed, not asserted to be upstream release version.

Run history check from repository root using Go 1.25.0:

```sh
cd research-design/EXP-040-v1/history
go run . -trace ../../../experiments/EXP-038-v1/kernel-trace.json -out /tmp/outcome-history-new
cd ..
python check_history.py /tmp/outcome-history-new
```

For an independently rerun EXP-038 trace, use its new trace path instead. The oracle requires rejected conflicting histories under the modeled merchant/receiver contract; the old fixture is a regression comparator. Race scheduling and counts of double merchant acceptance may vary. The captured losing receiver responses, not model labels, cause the historical histories to violate the model.

TLA+ check (from the formal directory, a new working directory recommended):

```sh
java -cp /path/to/tla2tools.jar tlc2.TLC -workers 1 -config Safe.cfg Commitment.tla
java -cp /path/to/tla2tools.jar tlc2.TLC -workers 1 -config LegacyCommit.cfg Commitment.tla
java -cp /path/to/tla2tools.jar tlc2.TLC -workers 1 -config LegacyEffect.cfg Commitment.tla
```

Safe run should return zero. Both legacy runs intentionally show invariant failures and exit 12. These are bounded model checks with no liveness claim. Formal analysis, history oracle, digital evidence and external organization verification are different layers.

Next: cross-language RFC 8785, stateful property testing, portable rich authorization details, procurement/ODRL fit-gap, SCITT transparency, and separate enforcement/evidence/fulfillment assessments. Do not call the research gap established before capable existing implementations and independently operated trust roles have been compared.

### Executed canonicalization and stateful tests

```sh
python -m venv .venv-standards
. .venv-standards/bin/activate
pip install -r infrastructure/requirements.txt -r research-design/EXP-040-v1/canonical/requirements.txt
npm ci --prefix research-design/EXP-040-v1/canonical
python research-design/EXP-040-v1/canonical/run.py --output /tmp/outcome-jcs-new
python research-design/EXP-040-v1/stateful/run.py --output /tmp/outcome-stateful-new
```

The actual Python RFC 8785 package and independently implemented JavaScript canonicalize package agreed on 208/208 fixed and generated inputs; the old Python sorted/ASCII representation differed from JCS on 102. The older restricted ASCII/integer experimental profiles must keep their exact original digest encoding. Adopt the JCS adapter only for a new explicit profile version. Five invalid inputs (duplicate members, nonfinite values, out-of-range integer, unpaired surrogate) were rejected. See [raw JCS inputs and exact octets](results/canonical-results.json).

The Hypothesis state machine exercised the actual Python signed-token and SQLite kernel in 101 generated sequences, recording 2,726 durable state invariant checks, 725 commitment calls, 452 receiver calls, 406 over-budget attempts and 1,042 storage reopens. The deterministic state model tracks accepted grant and authority, not exact pre-computed results. See [raw operation sequences](results/stateful-results.json). This is one generated local workload, not an independent statistical reliability estimate or revocation/crash/network-partition evaluation.
