# Resource-local atomic permit and remote revocation acknowledgement

**Verdict:** The earlier live-introspection race does not require a new cryptographic protocol to resolve the narrow resource-local ordering problem. An ordinary database transaction orders one-shot consumption against revocation. Cross-process confirmation needs explicit acknowledgement semantics and loses availability under a broken link. This is bounded local evidence, not independent firms, production safety or a foundational technology claim.

## Methods

Two separate sandbox HTTP processes, unique Ed25519 keys, authority SQLite durable request/outbox journal, and actual PostgreSQL 16.2 resource store. Merchant-signed acceptance binds the exact signed grant and contract. Both resource arms validate the same signatures, explicitly install a one-shot permit, then lock it using SELECT FOR UPDATE. In the same database transaction a permit changes from open to consumed (with exactly one durable effect) or revoked. The state machine makes an already-consumed result explicit: a subsequent revocation does not undo work. The resource signs committed result state. The authority can verify that signed result without reading the resource database; the test harness separately observes resource state/events and authority journal for audit. This is separate process/store/key operation on **one administrator**, not independently administered evidence.

Both arms use the same competent underlying implementation, including durable outbox intent, resource locking, and eventual signed reconciliation. One exposes a **request accepted** response after the SQLite commit, before delivering to the resource. The other waits for resource confirmation before claiming effective revocation, reports unresolved if the response cannot be obtained, and distinguishes already consumed. Both eventually report exact resource state; the former does not call its local acknowledgement an effective revocation.

Actual HTTP interruption through a loopback proxy: disconnect before forward, or forward to resource, observe its actual committed signed response, then drop the client connection. The resource stays accessible to the consumption client. In another case the authority process is actually terminated and restarted with the same durable SQLite outbox before retry. No full WAN outage or independent authority authentication deployment is modeled. Exact signatures and known contract, not an AI model or prewritten answer key, govern execution.

Frozen [design](PLAN.json), first unscored DDL error retained, corrected reserved SQL column name before scoring. Two full fresh runs each with 30 cases per arm, 120 total decisions; three repeats of ten modes. Asynchronous arm explicitly delivers queued requests as a separate test action rather than a production autonomous relay. Concurrent race winner is measured rather than fixed. Signed artifact binding, transaction histories, actual proxy observations and persisted rows independently checked by [audit.py](audit.py). Raw data includes synthetic test signatures, no private keys, actual OAuth access tokens, money or user records.

## Results

Both runs produced identical aggregate counts. The concurrent winner was consumption in all twelve observed concurrent pairs; revoke-first is separately tested in both arms. Counts are constructed cases, not estimates of population risk.

| Observed across both runs | Request accepted first | Resource-confirmed response |
|---|---:|---:|
| Cases | 60 | 60 |
| Durable effects | 48 | 48 |
| Local request accepted acknowledgements | 42 | 0 |
| Effective resource revocation confirmed | 12 | 12 |
| Already consumed reported | 30 | 30 |
| Cases with unresolved remote response | 18 | 18 |
| Fault cases reconciled after recovery | 18/18 | 18/18 |
| Effects invoked after local request accepted | 18 | not applicable |
| Effect after resource-effective revocation | 0 | 0 |
| Duplicate durable effects | 0 | 0 |

The 18 effects after a local request acknowledgement include actual network interruptions and concurrent races. Request acceptance is not remote revocation; treating it as such would be a false guarantee. Both policies correctly use the same local resource boundary. Waiting for confirmation **does not reduce actual effects** in this matched test; it changes what can truthfully be claimed when the authority and resource cannot communicate. Both return unresolved when delivery was attempted but acknowledgement unavailable. When a revocation request was lost before reaching the resource, an open permit could still be consumed; reconciliation correctly reported already consumed. When the response was lost after commit, the resource remained revoked; retries recovered the signed state. This does not establish strict cutoff from an independently received OAuth revocation, or real irreversible external effects outside the resource transaction.

[Raw first-run rows](results/rows.json), [proxy](results/proxy.json), [metrics](results/metrics.json), [timing](results/timing.json); [repeat rows](results-repeat/rows.json), [proxy](results-repeat/proxy.json), [metrics](results-repeat/metrics.json), [timing](results-repeat/timing.json). Timing is observed local request latency, not a throughput or business integration benchmark. The request-only and confirmation requests do different amounts of work; not a speedup comparison. Race and timing may vary naturally on rerun.

## Architecture implication and next gate

Reuse database row-locking and the established transactional outbox pattern. Define accepted, pending, effective and already-consumed as distinct states; never claim revocation is effective without the resource's verified durable acknowledgement. Define the resource transaction as the local linearization point and expire or otherwise restrict usable permits under a disconnected authority according to explicit policy. A remote OAuth revocation cannot itself atomically change resource state. A distributed coordinator or lease/fencing protocol would impose different consistency/availability and trust constraints; do not present either as a new primitive.

The next acceptance gate is integrating a real authorization authority and separate merchant/resource APIs into this proven bounded ordering, checking revocation at exact contract terms, independently controlled evidence and network failure. Separately perform the strong AEP + UBL + in-toto service evidence comparison, including actual integration effort and independently controlled handover evidence. This experiment has not measured that. No real business is involved.

## Reproduction

From the supplement with Python 3.12, install the pinned requirements in an isolated venv; no paid service.
```sh
python -m pip install -r requirements.txt
sha256sum -c design.sha256
sha256sum -c audit-source.sha256
sha256sum -c artifacts.sha256
python run.py /tmp/fresh-revocation-barrier
python audit.py /tmp/fresh-revocation-barrier
python compare.py results /tmp/fresh-revocation-barrier
```
The comparison checks stable non-race counts and invariants, not exact scheduler outcomes. Code and synthetic raw evidence are open; no production identity, peer review, independent administration, security certification, novel protocol, or actual goods/services exchange. AI-assisted experimental authoring.

## Existing techniques

- [PostgreSQL 16 explicit row-level locking](https://www.postgresql.org/docs/16/explicit-locking.html) and [transaction isolation](https://www.postgresql.org/docs/16/transaction-iso.html): the resource transition is a conventional local transaction.
- [Transactional outbox guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html): durable request before delivery and idempotent reconciliation, not an assertion of remote-side effect. The test is a minimal implementation of the pattern, not the AWS service.
- [RFC 7009 OAuth token revocation](https://www.rfc-editor.org/rfc/rfc7009.html) and [RFC 7662 introspection](https://www.rfc-editor.org/rfc/rfc7662.html): earlier actual Hydra probe, separate from this synthetic grant state machine.
- [Live effect revocation race](../live-effect-boundary/README.md): the earlier failure and raw data remain preserved.
