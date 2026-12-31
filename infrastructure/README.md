# Outcome Commons infrastructure

This is the first reusable implementation, not experiment-only reconstruction. See the [draft contract](../protocol/CONTRACT.md), [third-party attribution](THIRD_PARTY.md) and [research evidence](../research-design/EXP-033-v1/PLAN.md).

- `service.py`: local merchant and receiver HTTP servers with separate durable databases
- `client.py`, `client.js`: independently coded non-AI clients
- `ucp_negotiation.py`: actual pinned upstream intersection implementation, Apache-2.0

Run in a disposable local environment only, on loopback. Python 3.11+ and Node 18+ are required, plus the pinned free jsonschema package. From the repository root:

```sh
python3 -m pip install -r infrastructure/requirements.txt
python3 -B research-design/EXP-033-v1/run.py --implementation infrastructure --output /tmp/outcome-commons-local-run
```

The runner launches two service categories, delivers only synthetic grants, records HTTP events and actual sink rows, and compares candidate and signed-merchant baseline. No external services or real transactions are contacted. Use a new output directory for each run. This is research infrastructure with a narrow experimental contract, not a public standard or production security system.
