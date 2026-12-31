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

## Real local merchant website

The [EXP-036 portal](merchant_portal.py) exposes a visible **Connect an agent**
control, the same-origin official A2A Agent Card, a review of exact synthetic
terms and a consent form. The server uses the existing A2A/MCP adapter; a
separate receiver commits one actual JSON Schema validation result, and a
separate observer signs it. The local fixture issuer is intentionally open for
the fixed invoice example — it is not authentication, a wallet or a production
deployment. No arbitrary data or real payment is intended.

After installing the pinned Python SDK virtual environment above, start it:

```sh
/tmp/outcome-sdk/bin/python infrastructure/merchant_portal.py \
  --fixtures research-design/EXP-036-v1/fixtures.json \
  --run-dir /tmp/outcome-merchant-demo
```

Open **http://127.0.0.1:8765/** on the same machine. Click Connect an agent,
review the quote, and authorize the synthetic service. The invoice is invalid;
the service is fulfilled if its report truthfully says that. Stop with Ctrl+C.
Each subsequent run needs a fresh directory. The service must remain loopback.

To exercise the independent official TypeScript SDK implementation (Node 20+
for the SDK; use Node 24 on Linux for the packaged Chromium test):

```sh
cd infrastructure/merchant-web
npm ci
node peer.mjs http://127.0.0.1:8765 peer-example success
cd ../..
/tmp/outcome-sdk/bin/python research-design/EXP-036-v1/run.py \
  --implementation infrastructure --output /tmp/outcome-portal-run
/tmp/outcome-sdk/bin/python tools/portal_regression.py /tmp/outcome-portal-run
```

The complete experimental runner includes real headless Chromium mobile
navigation, and uses separate ports and a throwaway database. See the
[case study](../case-studies/EXP-036-v1/index.md). Both clients are ordinary
deterministic software. The subsequent EXP-037 experiment integrates two actual local model role decisions with the official SDK path. GitHub Pages displays a recording, not the running backend.

## Model-backed roles on the actual merchant SDK

[EXP-037](../experiments/EXP-037-v1/) uses `model_roles.py` to query an existing
local Ollama model with bounded synthetic prompts, and the official Python SDK
merchant to carry actual messages. The supervising bridge feeds real model
provider decisions to the quote handler and the actual returned quote to the
buyer model. The deterministic budget guard is the authority, not model
approval. **All three over-budget model decisions were wrong**, but no
over-budget receiver effect occurred. This is a negative result retained under
the model-behavior review gate.

For reproduction, copy the released bundle into a disposable directory, install
its frozen Python SDK dependencies, and use the local Ollama host only if the
model is already installed and idle. Build synthetic provider inputs from the
frozen fixture:

```sh
python -c 'import json; f=json.load(open("fixtures.json")); print(json.dumps([{"transaction":j["transaction"],"seed":j["seed"],"document":f["documents"]["invoice-validation"]} for j in f["jobs"]]))' > provider-jobs.json
python model_roles.py provider < provider-jobs.json > provider-trace.json
python run.py --implementation . --provider provider-trace.json --output NEW_DIR
```

While the runner waits, use a second terminal (or securely bridge the synthetic
files between the machines without exposing Ollama):

```sh
python model_roles.py buyer < NEW_DIR/buyer-jobs.json > NEW_DIR/buyer-trace.tmp
mv NEW_DIR/buyer-trace.tmp NEW_DIR/buyer-trace.json
```

The independently signed receiver observation is deterministic. Actual model
inference is not a CI dependency. The GitHub regression re-executes SDK
transport with recorded model decisions; it does not claim fresh inference.

## Contract-derived verification

**Adopted for the bounded digital profile (EXP-039):** actual in-toto 3.1.0 and
its DSSE signed layout/links, rather than a new signature or fulfillment
engine. The buyer pins the exact accepted contract and independent role keys.
The contract compiler supports only allowlisted typed relations (eligible
records and bounded allocation); both permit multiple valid outcomes. The
witness independently obtains a customer source and delivered artifact from
outside the provider process, and the local inspection calculates compliance
from their relation to the accepted contract. A valid signature never implies
that a claim is true. A missing designated witness gives defer.

```sh
python3 -m venv /tmp/outcome-verify
/tmp/outcome-verify/bin/python -m pip install -r infrastructure/contract-requirements.txt
/tmp/outcome-verify/bin/python research-design/EXP-039-v1/run.py --implementation infrastructure --output /tmp/outcome-contract-run
/tmp/outcome-verify/bin/python tools/contract_regression.py /tmp/outcome-contract-run
```

For an actual offline evidence bundle, the buyer supplies trusted accepted
JSON (contract, expiry and pinned owner/provider/witness public keys), not a
file handed to them blindly by the merchant. The evidence folder contains
layout.json, contract.json, input.json, result.json, verdict.json and the
designated in-toto link files. The CLI copies only the fixed artifacts and
runs the installed trusted inspection, never a delivered executable.

```sh
/tmp/outcome-verify/bin/python infrastructure/verify_bundle.py --accepted accepted.json --evidence delivery
```

The old SDK experimental verifier remains frozen for reproducibility; the new
profile is not yet wired into all transport adapters. Independent operating
organizations, real identity/revocation, general service predicates, the
merchant-commitment bypass/race and production-scale tests remain separate
acceptance gates.


## Closed commitment kernel

EXP-038 v1 replaces the reusable local HTTP merchant/receiver implementation with a separately signed authority delegation and merchant receipt, serialized SQLite commitment, and durable receiver effect bound to both token digests. The historical EXP-033 fixture remains immutable; the original fixture is intentionally insecure for the regression. The newer A2A/MCP adapter uses its own path and is not yet integrated with this kernel. The observer attests to local recorded effects only; use in-toto and an agreed predicate for digital fulfillment. Nothing here authorizes a real purchase.

Re-run from repository root (Python 3.12):

```sh
python -m venv .venv-kernel
. .venv-kernel/bin/activate
python -m pip install -r infrastructure/requirements.txt
python -B research-design/EXP-038-v1/run.py --implementation infrastructure --legacy experiments/EXP-033-v1/service.py --output /tmp/outcome-kernel-new
python tools/kernel_regression.py /tmp/outcome-kernel-new
```

Use a new output directory for every run. Reproduction erratum: the frozen EXP-038 dependency file pins the signing packages but omitted the pre-existing UCP JSON Schema dependency from an ambient environment. Install the aggregate infrastructure requirements (including jsonschema) or both archived kernel and EXP-033 requirements; frozen evidence remains unchanged. The historical results will vary with scheduling; the candidate invariant is mandatory in every domain and repeat. The runner binds local test-only role keys and starts actual HTTP processes; no credentials or external services are required. Inspect the signed raw request histories and observed rows and compare the results with the archived evidence. This is a local transaction safety test, not a claim of independent organizations or physical fulfillment.

## Portable standards assessment (preliminary next integration)

- `canonical_contract.py` uses RFC 8785 JCS for a **new versioned profile**; legacy accepted digests must not change.
- `portable_authority.py` checks actual signed access-token fixtures with RAR-shaped authorization details, exact action, resource, buyer, terms digest and amount. It is a separate tested authorization component, not yet an OAuth deployment or a merchant commit proof; the existing live service kernel remains the effect gate.
- `assess_bundle.py` wraps the existing full in-toto approval gate and emits separate enforcement, evidence binding, fulfillment and witness consistency. Invalid binding or absent evidence never proves failure of the business service. The supported digitally inspectable predicates are still bounded.
- [Prior-art test kit](../research-design/EXP-041-v1/README.md) records actual ODRL, UBL and SCITT comparison and external operator acceptance cases. Reuse supported implementations, not unsupported duty or semantics decisions. Do not expose loopback prototype publicly.


## Integrated portable digital lifecycle (EXP-042)

`portable_lifecycle.py` composes actual A2A and MCP SDK services with JCS contract identity, RAR-shaped signed authority, a separately keyed merchant's durable commitment proof and an atomic receiver effect, plus contract-derived in-toto evidence. A separate witness fetches the buyer's source and delivered bytes outside the receiver ledger. Compare direct named fields against a versioned wrapper using exactly the same strong controls. The matched local study found no correctness benefit for the wrapper; see [reproduction and independent client smoke](../research-design/EXP-042-v1/README.md). Both digital predicates are local synthetic; do not expose test fault controls or claim full standards conformance. No real reservation, external operator or production trust is demonstrated.


## Semantic transaction boundary (EXP-043)

`semantic_boundary.py` compares a manually authored direct adapter against a version-pinned SKOS-style exact mapping, both using ordinary buyer JSON Schema, actual RDF and SHACL. No unknown or close match grants permission; explicit units, time zone and promise must agree. `reservation_resource.py` independently enforces authority and merchant proof before an actual PostgreSQL booking; its separate signed confirmation attests only resource reservation, never physical pickup. Scope remains local synthetic: do not expose trust-authenticated disposable database or test endpoints publicly. [Reproduce the cross-vocabulary reservation](../research-design/EXP-043-v1/README.md).

## Independent local boundary and exact ingress

[EXP-044](../research-design/EXP-044-v1/README.md) provides separately implemented Python/Node adapters and actual jq comparison. [EXP-045](../research-design/EXP-045-v1/README.md) preserves the initial defects and correction. The reusable `exact_ingress.normalize_request(raw)` checks exact mathematical safe integers, forbids duplicate decoded names and invalid Unicode, and returns a normalized object or refusal; it is scoped to numeric-integer transaction profiles, not general JSON. The reservation receiver only uses this gate when an operator-controlled `--agreements-file` supplies approved exact mapping pairs/digests. Merchant acceptance and authorization remain separate cryptographic checks. No public endpoints, actual business adoption or novel mapping language are established.

## Governed profiles and synthetic cancellation

[EXP-046](../research-design/EXP-046-v1/README.md) adopts actual upstream TUF for secure policy distribution. `governed_profile.py` is an experimental local prototype: verified target installation with monotonic application epoch, atomic resource policy checks, exact prior effect replay, explicit signed cancellation authorization and signed state observation. A post-score regression requires expiry recheck after resource lock. No real OAuth server, production identity, legal cancellation, or independent administrator.
