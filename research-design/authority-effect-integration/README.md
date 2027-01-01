# Current OAuth authority versus a bounded resource-local lease

**Result:** A short verified lease trades stale authority risk for availability, exactly the trade-off already described by OAuth token introspection specifications. Resource-side effective revocation remains enforced by ordinary local transactions. This does not establish a new foundational primitive.

## Methods

Actual Ory Hydra 2.3.0 (pinned upstream binary), actual PostgreSQL 16.2, separate authority, merchant and resource HTTP processes with distinct Ed25519 keys. A machine OAuth token is issued by Hydra, then the authority verifies the exact JWT signature, issuer, audience, client, scope, expiry and current active state and signs a contract-bound grant with the token digest. The separate merchant rechecks authority before signing acceptance of the exact grant and contract. The resource independently verifies both signatures, the exact contract, the actual token hash/claims, and live authority before it installs a one-shot permit. This is a sandbox machine-client scope, not a user's OAuth consent or an independently operated business.

Both arms enforce identical signed terms, resource-local row lock, atomic permit state and recorded booking-shaped effect, and prior signed resource revocation/outbox recovery. Only the consumption-time policy varies:

- **Live** checks actual Hydra introspection after the row lock and refuses when current authority is unavailable or inactive.
- **Lease** uses the previously verified authority and a fixed deadline in the resource's database. It can operate while Hydra is unavailable but can use stale authority. The deadline is the earlier of the contract's lease interval and the signed access token's expiration.

Both recheck JWT validity after waiting for the lock and condition the actual state update on the database clock; the effect is inserted in the same transaction. The tested boundary is the resource's conditional state update, not an instantaneous remote issuer revocation or the wall-clock moment of eventual commit. Database clock is trusted for this local trial, no distributed-clock/fencing guarantee. Both arms preserve a signed already-consumed result for idempotent retries rather than repeating effects.

The authority's revocation endpoint first calls actual Hydra token revocation and, on HTTP 200, invokes the existing durable SQLite outbox and sends the separately signed resource revocation. It only claims resource-effective revocation after a signed persisted result. An actual proxy drops a connection before forwarding, or drops the resource's response after it has committed; actual authority process restart is followed by retry using the same outbox file and the same exact grant. No atomic transaction spans Hydra and the outbox: a crash between issuer revocation and durable request persistence is not tested, and no automatic outbox background relay is implemented. An explicit direct issuer revocation without the resource update is tested separately. The original after-check/before-write race is preserved in the [previous experiment](../live-effect-boundary/README.md); this trial does not prove immediate global revocation. The issuer admin introspection endpoint and HTTP traffic are local development interfaces, not authenticated external TLS production interfaces.

Initial design scored 48 local cases, preserved with source and raw results. We then strengthened the deadline to cap it at verified JWT expiry and recheck after a wait, and added an actual token expiry control. First revised bootstrap failed before any cases because JWKS readiness was not established; preserved log/source and bounded retry plus SQL deadline predicate added before revised scoring. Two fresh revised runs of 52 cases (13 modes × 2 repetitions × 2 arms), all included. Fresh JWT expiry configured at 8 seconds; short resource lease 800 milliseconds, ordinary requested lease 10 seconds subject to JWT cap. For expiry cases, actual PostgreSQL lock wait is observed via pg_stat_activity, then the holding transaction releases only after the database deadline, measured against token expiration in the token-expiry cases. Arm and lease choice are agreed fixture fields, not untrusted client authority in a production policy. No human effort metric. No claim of independent replication or production security.

## Results

Two revised runs. Counts refer to constructed local cases, not a probability of business failures.

| Measured | Live check | Bounded lease |
|---|---:|---:|
| Cases | 52 | 52 |
| Durable booking-shaped effects | 8 | 20 |
| Effects after direct OAuth revocation or issuer revocation with delivery interrupted | 0 | 8 |
| Effects while issuer process stopped | 0 | 4 |
| Holds while issuer stopped | 4 | 0 |
| Effective resource revocation confirmed before consume | 4 | 4 |
| Effects after effective resource revocation | 0 | 0 |
| Duplicate effects | 0 | 0 |
| Interrupted response/outbox restart reconciled | 8/8 | 8/8 |
| Short resource lease expired during lock wait, denied | 4/4 | 4/4 |
| Actual OAuth token expired during lock wait, denied | 4/4 | 4/4 |

Valid and duplicate controls each produced one durable effect, and the distinct missing-merchant, wrong audience, wrong scope and replacement-token cases produced none. In the cache arm, 4 effects followed direct OAuth revocation with actual issuer introspection confirming inactivity; another 4 followed successful issuer revocation but a dropped request to the resource. These are not reported as safe under an immediate-revocation promise. The cached authority remains locally usable until effective resource revocation or expiration. Both arms recover a signed durable state from the resource even after losing its acknowledgement. An already-consumed result is not a new effect. No evaluation of every possible interleaving, sustained traffic, network geography or physical fulfillment.

Raw [revised rows](results/rows.json), [proxy observations](results/proxy.json), [metrics](results/metrics.json), [environment](results/runtime.json); [fresh repeat](results-repeat/); [initial run](initial/) and [unscored bootstrap](unscored-bootstrap/). Actual ephemeral bearer tokens and client secrets are intentionally not archived; raw records preserve token digests, observed expiry, role public keys, signed grant/commitment/state, request timing, local database histories and outbox acknowledgements. The audit recomputes signatures and local link/state invariants. Fresh rerun is necessary to verify the bearer signature and active-state operations.

## Decision and next test

Use current introspection for sensitive actions; if an operator explicitly accepts bounded cached authority, enforce its expiry in the resource itself and do not promise immediate OAuth revocation. Do not invent another authorization primitive. [RFC 7662 §4](https://www.rfc-editor.org/rfc/rfc7662.html#section-4) already describes cached introspection risks and expiration limits; [RFC 7009](https://www.rfc-editor.org/rfc/rfc7009.html) describes revocation propagation and short-lived credentials. PostgreSQL's [row locking](https://www.postgresql.org/docs/16/explicit-locking.html) and [transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) were adopted rather than reimplemented as a protocol.

The principal unresolved challenge is cross-operator trust and governance: agree on a cutoff policy, authenticate distinct endpoints, recover when failure occurs between issuer revocation and resource request, test genuine independent operators and actual domain-specific delivery and measure integration effort. This local composition supports a design, not a new technology claim. No live payments, actual business user, physical pickup or external certification. AI-assisted experimental authorship.

## Reproduce
From repository root in an isolated Python 3.12 environment:
```sh
python -m pip install -r research-design/revocation-barrier/requirements.txt 'PyJWT[crypto]==2.13.0'
curl -fL https://github.com/ory/hydra/releases/download/v2.3.0/hydra_2.3.0-linux_sqlite_64bit.tar.gz -o /tmp/hydra-2.3.0.tar.gz
echo '9a05dca5076427d18f6a57bc58542c75989a0e37a605c85962ffc8a7cc3ba707  /tmp/hydra-2.3.0.tar.gz' | sha256sum -c -
mkdir -p /tmp/hydra-2.3.0
tar -xzf /tmp/hydra-2.3.0.tar.gz -C /tmp/hydra-2.3.0 hydra LICENSE
sha256sum -c research-design/authority-effect-integration/design.sha256
sha256sum -c research-design/authority-effect-integration/artifacts.sha256
python research-design/authority-effect-integration/run.py /tmp/hydra-2.3.0/hydra /tmp/oc-authority-effect
python research-design/authority-effect-integration/audit.py /tmp/oc-authority-effect
cmp /tmp/oc-authority-effect/metrics.json research-design/authority-effect-integration/results/metrics.json
```

### CI reproduction harness amendment (2027-01-01)

The [14:25 UTC workflow attempt](https://github.com/wizzacx/outcome-lab/actions/runs/53151043621) stopped before scoring any authority-effect case: the first unscored public token request returned no HTTP status. The two earlier workflow attempts passed this step. The cause of that transport failure is not established.

The original frozen runner, plan, implementation, recorded results and manifest are unchanged. For CI reproduction, `run-ci.py` now requires both listeners to report ready, registers the test client, permits bounded retries of only the unscored token request on transport/5xx errors, and requires JWKS readiness. The status/exit/log-size diagnostics omit credential and response bodies. It also ensures the two selected listener ports differ. The scored token requests still fail immediately on an unexpected result, and the original case matrix, operation ordering, audit and exact metric comparison remain unchanged. `ci-reproduction.sha256` identifies the amended runner. This is a harness reliability change, not a new experiment or guarantee.

The operator-handoff reproduction now runs as a separate CI job, with the same pinned standards and checks. Publication still requires that job **and** full validation and both isolated peers to succeed. No failed run is counted as scored evidence.

A local CI-style reproduction using the amended runner completed all 52 scored cases with byte-identical audited metrics (SHA-256 `12b381e0b6608cd7a4a37e320d984bf2592be1b782f00b6fbb73d882d9b41048`). Startup observed both listeners ready, client registration 201, warm token 200 and JWKS 200. This did not reproduce the earlier transport error and does not establish its cause. The scored source following JWKS readiness is byte-identical to the frozen runner. GitHub CI and Pages deployment remain separate checks.
