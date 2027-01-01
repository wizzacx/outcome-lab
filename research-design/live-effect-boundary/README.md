# Live authority at the durable effect: preliminary measured boundary

**Status:** Two actual local runs on separate disposable Ory Hydra and PostgreSQL instances. The narrow race is reproduced; no production guarantee or novelty claimed. This supplement uses a separate minimal resource-owner runner, not an integration into the production/previous EXP-043 HTTP receiver. No independent business or real pickup.

## Methods
- Actual Ory Hydra v2.3.0 binary checksum verified; JWT client credentials, revocation request and RFC 7662-style introspection over loopback HTTP.
- Actual PostgreSQL 16.2 resource-effect table with GiST exclusion constraint and transaction-scoped resource advisory lock. The observer queries via a separate read connection, signs effect fields with a test resource key and verifies the signature. This is process/connection separation, not organizational independence. No payment or physical service occurs.
- Both policies verify a signed, scoped RAR-shaped local grant with the existing portable-authority adapter and signed merchant commitment binding the exact terms and grant digest. The local grant also binds the actual Hydra access-token digest. Both verify the Hydra JWT, its pinned issuer key, audience, client identity and scope. The stronger arm additionally checks current introspection **after** the database lock. The Hydra token is machine-scoped, not native transaction-specific user RAR.
- Nine paired cases, two repeats per arm, two fresh full runs (72 decisions total). In the lock-wait case, an independent DB connection holds the resource lock until the worker is observed in PostgreSQL's advisory-lock wait; then revocation returns HTTP 200 before release. In the final race case, revocation completes after authority validation and before INSERT. Issuer outage actually terminates Hydra. Each case has its own transaction, resource and token.
- Freeze: [PLAN.json](PLAN.json), initial source and checksum retained, one early unscored JWKS/bootstrap error; fixed before the first scored run. Second full run retains additional sandbox-only signed local grants/receipts but no bearer tokens, private keys or actual identities. Record SHA-256 checksums and exact raw HTTP/DB timing. Readback is signed, but an independent process outside resource-owner administration is not demonstrated.

## Results (computed from actual recorded rows)
Both full runs have exactly matching aggregate metrics; the counts below combine two runs. Cases are constructed, not independent samples from a population.

| Scenario | Offline signed authority + commitment | Same + live introspection after lock |
|---|---:|---:|
| Valid | 4/4 durable effects | 4/4 durable effects |
| Missing merchant commitment | 0/4 | 0/4 |
| Wrong scope | 0/4 | 0/4 |
| Wrong audience | 0/4 | 0/4 |
| Substituted access token | 0/4 | 0/4 |
| Revoked before entry | 4/4 | 0/4 |
| Revoked during lock wait | 4/4 | 0/4 |
| Revoked after authority check, before INSERT | 4/4 | 4/4 |
| Issuer stopped | 4/4 | 0/4; all four unresolved |
| **All durable effects** | **20/36** | **8/36** |

Each full run records 14 signed durable readbacks; both audits recompute readback signatures, request/response token digest binding and measured monotonic ordering. The additional repeat re-verifies exact local grant and receipt signatures with public keys (historical signature appraisal, not current token validity). The actual Hydra bearer credential is redacted and live JWT verification must be freshly reproduced.

## Decision
Use live introspection at the locked effect boundary when current revocation matters; it prevents effects in the measured before-check scenarios. It **does not** make the remote authorization decision and database effect atomic. An HTTP 200 revocation can precede an actual database write even in the stronger arm. This refutes a strict claim that current-introspection checks alone enforce a no-effect-after-revocation cutoff. It does not refute OAuth's documented revocation semantics or prove these mechanisms novel: revocation confirmation, propagation and resource action ordering are distinct.

The contract must specify an explicit linearization point and which revocation ordering is promised: e.g. an authorization lease/consumption accepted atomically with the effect, a coordinated revocation barrier enforced by the resource transaction, or a different consistency/failure policy. Test an established transaction/fencing/coordinator approach before introducing a new protocol. Compare costs and availability under actual partitions. A shared local database can enforce local ordering, but cannot by itself make independent issuers or firms atomic. Do not claim a production cutoff or physical pickup.

## Reproduce
Use Python 3.12, cryptography 50.0.0, rfc8785 0.1.4, PyJWT 2.13.0, pgserver 0.1.4 and psycopg[binary] 3.3.11; download Hydra official v2.3.0 Linux SQLite amd64 archive, confirm SHA-256 9a05dca5076427d18f6a57bc58542c75989a0e37a605c85962ffc8a7cc3ba707, extract hydra. From supplement:
```sh
sha256sum -c design-repeat.sha256
python run.py /path/to/hydra /tmp/fresh-live-effect
python audit.py /tmp/fresh-live-effect
cmp /tmp/fresh-live-effect/metrics.json results-repeat/metrics.json
```
The comparable metrics are exact; key material, HTTP ports, wall times and actual timing logs differ by execution. No measurement of cross-organization human integration effort.

References: [RFC 7009](https://www.rfc-editor.org/rfc/rfc7009.html), [RFC 7662](https://www.rfc-editor.org/rfc/rfc7662.html), [Ory Hydra release](https://github.com/ory/hydra/releases/tag/v2.3.0), [PostgreSQL locking](https://www.postgresql.org/docs/16/explicit-locking.html). Prior Outcome Commons EXP-043, EXP-046 and EXP-047 established separate pieces. AI-assisted experiment authoring, no independent peer review.
