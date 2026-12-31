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

## Two model-backed service agencies

[EXP-034](../experiments/EXP-034-v1/) is a working local buying agency and provider agency. It uses an existing Ollama model and A2A v0.3-shaped Agent Card, JSON-RPC messages and task artifacts. The provider actually normalizes synthetic data and the buyer checks the delivered result against the accepted quote. No paid APIs, real purchases, or external service calls. The agents share the same installed model; the transport is a narrow handwritten subset, not the official SDK.

On a machine with idle Ollama and an already installed qwen3.5:4b model:

```sh
python3 infrastructure/agency_blind.py > agency-run.json
```

The original pilot is `agency_pilot.py`; its fault label leaked into the buyer prompt and the corrupted service was not executed. The blinded follow-up fixes that flaw; inspect the frozen source, raw role messages, RPC exchanges, metrics and coverage gate. Next: SDK-backed agencies and the durable service receiver under an authenticated commitment contract.

## Official SDK agency adapter

The [EXP-035 implementation](sdk_agency.py) replaces the handwritten agency
transport in the earlier pilot with the actual official A2A SDK (1.4.1,
protocol 1.0 JSON-RPC) and MCP SDK (2.4.1, protocol 2026-07-28). The buyer is
ordinary deterministic software. Separate provider and receiver services
are launched on loopback; the receiver performs real JSON Schema validation
and persists uniquely scoped results. A separate read-only observer subprocess
signs observed results with its own ephemeral Ed25519 key. The test harness
generates synthetic scoped grants, with no private key publication.

```sh
python3 -m venv /tmp/outcome-sdk
/tmp/outcome-sdk/bin/python -m pip install -r infrastructure/sdk-requirements.txt
/tmp/outcome-sdk/bin/python research-design/EXP-035-v1/run.py --implementation infrastructure --output /tmp/outcome-sdk-run
/tmp/outcome-sdk/bin/python tools/sdk_regression.py /tmp/outcome-sdk-run
```

See the [frozen plan](../research-design/EXP-035-v1/PLAN.md), [evidence bundle](../experiments/EXP-035-v1/), and [case study](../case-studies/EXP-035-v1/index.md).
The adapter is a research-only local application of existing protocols, not a
full conformance implementation, a deployed trust service or an independently
operated observer. Its tools enforce a synthetic authorization scope rather
than using AI to decide whether a commitment was fulfilled.
