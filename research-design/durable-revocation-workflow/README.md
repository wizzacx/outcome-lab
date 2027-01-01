# Durable execution closes the issuer-to-resource crash gap

**Question:** Do existing durable workflow mechanisms recover actual OAuth-to-resource revocation after the worker fails before acknowledging a remote effect, without requiring another business transaction protocol?

## Method

The preceding integration identified an important defect: issuer revocation occurred before durable resource revocation intent had been recorded. If the process failed between those operations, the issuer could already be revoked but the resource would never receive a revocation request.

We use the same actual Ory Hydra 2.3.0 developer issuer, PostgreSQL 16.2 resource with a one-shot permit, separate authority, merchant and resource HTTP processes with distinct keys, and the exact existing signed-grant and merchant-acceptance checks. Each fixture receives a real machine OAuth token. The workflow references only the agreed transaction and contract digest. A separate local vault encrypts the bearer with Fernet and stores it in a private SQLite database; activities retrieve, decrypt and verify the exact grant and token binding only as needed. The vault is a sandbox demonstration, not a production secret manager; all processes share one administrator. No actual bearer, private key or encrypted vault contents are archived. Workflow event history contains the transaction reference and signed safe results, not bearer material.

Three designs:

- **Competent SQLite reference:** durably record a unique intent before the first issuer call, checkpoint issuer success, retry the resource's idempotent signed revocation, persist its verified receipt. An explicit external supervisor restarts the worker with the same queue file.
- **Actual Temporal:** upstream CLI v1.11.0 / development server v1.33.0 with persistent SQLite state and upstream Python SDK v1.38.0. A durable workflow starts before any activity; two separately retriable issuer and resource activities use the same actual external calls and signature checks. Activity timeout and bounded policy govern worker replacement. Check actual persisted workflow history and completion.
- **Legacy negative control:** call the actual issuer before persisting a dispatch intention, then deliberately kill the worker at that gap. Vault possession is not dispatch intent; restarting the queue worker finds no task. This is not the strong comparison arm.

Seven modes per arm, two repetitions per run: normal; actual process exit before issuer call; actual process exit after an HTTP 200 from issuer but before a progress checkpoint; actual process exit after receiving the signed resource response but before the local checkpoint/activity return; actual proxy forwards to resource, observes the real committed signed result, then disconnects before returning it; duplicate intent submission; real already-consumed state. In the Temporal crash-after-issuer cases we also stop and restart the actual development server using the same persisted event store, an additional engine-recovery control not applicable to the serverless SQLite queue. Worker crash injects a persistent one-time marker and exits the process, not a simulated response. Both arms replay actual idempotent issuer revocation where necessary and idempotent signed resource revocation; no exactly-once HTTP delivery claim. Already-consumed is preserved, not undone.

Before execution the question, matrix, architecture and sources were content-hashed. First full run scored. The first repetition attempt failed at cold Hydra token issuance before any scored cases; retained the original source and failure, added bounded pre-score issuer warm-up readiness retry, did not change the scored paths. Fresh repetition uses the same modes with fresh keys, databases, processes and issuer. No external preregistration or independent administrator.

Raw records include separately observed resource state/events, signed grants and receipts, actual HTTP and proxy observations, worker exit codes, and upstream Temporal history before worker execution and after completion. The audit verifies artifact binding/signatures, one durable transition, resource and issuer call counts, workflow event type and completion, and decodable history payloads for inadvertent bearer material. Full live rerun validates actual bearer token signatures and current state; the historical record intentionally omits bearer values.

## Results

Both completed full runs reproduced identical aggregate metrics. The 56 strong-arm cases (28 per arm) and four negative controls are constructed local cases; no independent business or population failure-rate claim.

| Observed across the two runs | Durable SQLite reference | Actual Temporal | Legacy crash control |
|---|---:|---:|---:|
| Cases | 28 | 28 | 4 |
| Verified resource result recovered | 28/28 | 28/28 | 0/4 |
| Resource still open after issuer revoked / worker restart | 0 | 0 | 4 |
| Actual worker exit at a fault point | 12 | 12 | 4 |
| Actual issuer HTTP calls | 32 | 32 | 4 |
| Actual resource HTTP calls | 36 | 36 | 0 |
| Lost response reconciled | 4/4 | 4/4 | not applicable |
| Duplicate intent controls | 4 | 4 | not applicable |
| Actual dev-server restarts recovered | not applicable | 4/4 | not applicable |
| Already-consumed effects preserved | 4 | 4 | 0 |
| Duplicate effects or effects after effective resource revocation | 0 | 0 | 0 |

When the legacy process exited after the issuer returned 200, no dispatch record existed in the queue. Restarting that queue worker found no work. All four resource rows remained open despite actual issuer inactivity. The control does **not** establish that the resource produced an unauthorized effect, or that an operator could never manually reconcile the lost intent. Both competent designs record intent before the first remote call and successfully retry a repeatable operation; neither assumes that a completed workflow alone proves the external effect. Signed resource state is required.

Actual Temporal history shows two completed activities per workflow. For issuer crash cases the recorded issuer activity attempt is at least two, and similarly for resource crash/lost response. All four server restarts recovered the same persisted workflow history. The two strong arms have identical observed remote-call and durable-outcome counts. The local median measured end-to-end interval was 775,453 µs for SQLite and 2,446,758 µs for Temporal. This includes process launch, configured timeout and restart supervision, and extra server restart control only for Temporal; fixed arm order and differing recovery mechanisms make it **descriptive, not a production speed or throughput comparison**. No actual human integration time measured.

[First-run rows](results/rows.json), [activity events](results/activity-events.json), [proxy observations](results/proxy.json), [raw Temporal histories](results/temporal-history.json), [metrics](results/metrics.json), [runtime](results/runtime.json). [Fresh repeat](results-repeat/), [initial source](initial-source/), [unscored bootstrap failure](unscored-bootstrap/), [source/runtime provenance](provenance.json).

## Decision

Adopt established durable-intent or workflow mechanisms and repeat-safe business endpoints. The result narrows the technical gap rather than supporting a new foundational protocol. Temporal documents the activity retry/idempotence requirement explicitly ([activity definition](https://docs.temporal.io/activity-definition), [event history](https://docs.temporal.io/encyclopedia/event-history)). The actual CLI v1.11.0 development server used here has a persistent local store ([server command reference](https://docs.temporal.io/cli/command-reference/server)); it is not a production cluster, SLA or independent administrative domain. The SQLite reference has its own durable checkpoint and explicit restart supervisor. Both use the same [RFC 7009](https://www.rfc-editor.org/rfc/rfc7009.html) revocation and signed resource-atomic state from prior work. Neither provides a global atomic issuer-resource transition. No test of permanent issuer or resource outage, revoked/expired recovery credential, key separation across organizations, production TLS/secret manager or irreversible physical effect. A true time-bounded cutoff is still a separate negotiated policy.

The [independent operator trial plan](OPERATOR-TRIAL-PLAN.md) is now the essential gate. Actual independently controlled businesses, real service observations and measured human integration/revision effort may falsify a foundational technology claim. No external participant enrolled or contacted. AI-assisted experimental authoring; no external peer review, independent replication, standards certification or paid external service.

## Reproduce

From repository root with Python 3.12:

```sh
python -m pip install -r research-design/durable-revocation-workflow/requirements.txt
mkdir -p /tmp/oc-wf-tools
curl -fL https://github.com/ory/hydra/releases/download/v2.3.0/hydra_2.3.0-linux_sqlite_64bit.tar.gz -o /tmp/oc-wf-tools/hydra.tar.gz
echo '9a05dca5076427d18f6a57bc58542c75989a0e37a605c85962ffc8a7cc3ba707  /tmp/oc-wf-tools/hydra.tar.gz' | sha256sum -c -
tar -xzf /tmp/oc-wf-tools/hydra.tar.gz -C /tmp/oc-wf-tools hydra
curl -fL https://github.com/temporalio/cli/releases/download/v1.11.0/temporal_cli_1.11.0_linux_amd64.tar.gz -o /tmp/oc-wf-tools/temporal.tar.gz
echo 'aa4f18975ef08c367052549568e06f94038a6c3755c4581fa1556f5eb62fa24f  /tmp/oc-wf-tools/temporal.tar.gz' | sha256sum -c -
tar -xzf /tmp/oc-wf-tools/temporal.tar.gz -C /tmp/oc-wf-tools temporal
sha256sum -c research-design/durable-revocation-workflow/design.sha256
sha256sum -c research-design/durable-revocation-workflow/artifacts.sha256
python research-design/durable-revocation-workflow/run.py /tmp/oc-wf-tools/hydra /tmp/oc-wf-tools/temporal /tmp/oc-wf-fresh
python research-design/durable-revocation-workflow/audit.py /tmp/oc-wf-fresh
cmp /tmp/oc-wf-fresh/metrics.json research-design/durable-revocation-workflow/results/metrics.json
```
