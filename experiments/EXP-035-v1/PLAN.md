# EXP-035: SDK-backed agency adapter

## Motivation
EXP-034 used actual local model role decisions but handwritten A2A messages,
one service thread, a trivial oracle and no persistent receiver or real signing.
Now exercise the official free A2A SDK 1.4.1 (protocol 1.0 JSON-RPC) and official
MCP Python SDK 2.4.1 (negotiated 2026-07-28 in smoke), not another homemade
transport. Independent ordinary software client and separate provider and
receiver subprocesses are first-class; no model calls when the Mac is offline.

## Frozen design
Two synthetic schema validation service domains with different invalid documents.
Use real Draft 2020-12 schema validation. The provider's claimed output is
subject to a separately defined expected report, exact quote and signed
downstream observation. The quote price is artificial test credits, not money.
A fresh Ed25519 authority key in the test harness issues a scoped grant (audience,
transaction, quote digest, expiry, synthetic maximum cost). The receiver
validates the signature and scope before execution; it inserts at most one
atomic SQLite row per transaction and replays a matching row. A separate
short-lived observer process generates its own Ed25519 key, reads the database
in read-only mode, and signs each stored report and commitment digest. Both
policies share these actual executions. No private keys are released.

Eight scenarios per domain and repeat, three repeats (48 transactions, 96 paired
dispositions). See fixtures.json. On a retry-after-failed-task case the first
task deliberately fails after the receiver insert, then a new A2A task retries.
On concurrent-retry, two SDK client calls are issued concurrently for the same
transaction. This is an injected failed acknowledgement/task and a local
paired concurrency exercise, not actual process/network loss or scale testing.
For missing-observation the harness withholds the genuine observer record from
the verifier; the raw observer record remains for effect counting. Tamper changes
the provider returned report (not the actual database row). Expired and forged
grants and altered documents should never commit an effect.

Baseline: last A2A task complete means approve; other terminal states reject.
Candidate: reject non-completed tasks, defer absent/untrusted observation, else
approve only on matching transaction, quote, artifact/observer report digests,
and fixed expected report. Compare the same exchanges, not all capabilities of
the upstream SDK. Scope/retry mechanisms are shared, not a claimed comparative gain.
Gate: all eight dispositions per candidate domain/repeat; zero false approvals,
zero false rejections, one correct deferral; every expected receiver effect once,
no unauthorized effects, successful retries must have one first execution and
one replay on each pair. Raw A2A HTTP SDK request/response and MCP HTTP
request/response, observed tool lists and database-derived observations retained.
Descriptive timings and payload sizes only; outcomes not population estimates.

## Execution and limits
Run from root with an isolated venv: pip install -r infrastructure/sdk-requirements.txt;
python research-design/EXP-035-v1/run.py --implementation infrastructure --output NEW_DIRECTORY.
Smoke mode is an unscored connectivity/debug trial. The preregistered workload
does not run it. Protocol, model, schemas and keys are synthetic. Different
limits on actual actor identity, revocation, trust anchors, network interruption,
transport security and deployments remain open. No actual live service or
transactions. The same machine and harness administers authority, provider,
receiver and observer; distinct key and process do not imply organizational
independence. The SDK is actually exercised but no full protocol conformance
suite is claimed.
