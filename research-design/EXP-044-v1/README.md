# Independent local mappings, friction and real resource booking

This is a one-administrator trial, not a cross-organization business transaction.
Two independently authored HTTP services use different local vocabularies and
languages, private independent role state and keys. Direct mapping, a pinned
declarative profile, and existing jq transformation are compared in a matched grid.
The real PostgreSQL scheduler verifies signed authority, merchant acceptance and
approved mapping digest. No independently operated business or physical pickup is
established. See [formal results](../../case-studies/EXP-044-v1/index.md).

Reproduce using Python 3.12, Node 24, jq 1.7 or compatible and PostgreSQL supplied
by the pinned requirements:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r research-design/EXP-043-v1/requirements.txt
python research-design/EXP-044-v1/run.py --output /tmp/outcome44-new
python tools/independent_mapping_evidence.py /tmp/outcome44-new/trace.json
python research-design/EXP-044-v1/python/smoke.py
node --test research-design/EXP-044-v1/node/smoke.test.mjs
```

The frozen first design is Git commit `6b56e304a4fd2847df53fe8322284618dbf5903e`.
Verify design hashes at that commit. The current reusable receiver intentionally
contains the subsequent backward-compatible exact ingress improvement; current
CI re-executes the EXP-044 matrix as a regression. The historical first trace is
immutable. Read the [independent operator handoff](OPERATOR-TRIAL.md); no real business
has been recruited.
