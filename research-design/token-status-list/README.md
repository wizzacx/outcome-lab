# Credential status: privacy, cache and freshness

**Local supplement · 2027-01-01 · publication pending.** AI-assisted research; no independent operators, actual credential ecosystem, production security or peer review. Two fresh runs on one administrator.

## Question and prior art
Does a standard status list reduce requests and individual-credential observability while preserving current revocation information? [RFC 10100](https://www.rfc-editor.org/rfc/rfc10100.html), published December 2026, defines JWT/CWT status lists, privacy tradeoffs, validation and freshness alternatives. Sections 8.3 and 13.7 distinguish fetching a fresh copy, expiry and update intervals. Sections 12.1–12.5 discuss group anonymity and correlatable URI/index. We exercised actual released [@owf/token-status-list 0.12.0](https://github.com/openwallet-foundation-labs/identity-common-ts/tree/main/packages/token-status-list), not full conformance; package lock records exact bytes; inspected upstream commit in provenance. No new status primitive.

## Method
The [frozen plan](PLAN.json) defines 16 scenarios × four arms × two runs. A separate real HTTP issuer child process signs actual lists and individual status responses with disposable ES256 keys. Referenced JWT validation and the actual upstream list sign, fetch, verify and decompression APIs run before classification. Direct online signed status responses bind individual credential ID, exact token digest and time; this is a strong local comparator, not an RFC 7662 conformance claim. The list carries 8192 2-bit entries; status 0 valid, 1 invalid, 2 suspended, unrecognized status holds. Invalid/expired referenced JWTs do not trigger queries. Bound list URI, issuer, signature, expiration, zero skew, 10-second age limit and application cache deadline checked; HTTP max-age does not override signed claims. Actual 503 responses test outage, not an independent network partition.

The captured logical clock (not wall elapsed) starts at 0, list TTL 5 seconds and expiry 20; cache fetch at +2. Revocation occurs before +4 but is not published then; at +6 next list issued +5 contains revocation. Fetch-relative cache remains valid until +7, issuance-relative cache refreshes at +5. Test +8 and +12, including revoked, suspended, unknown, expiration, wrong key/URI/media, out-of-range and old replay. Expected policy-specific stale allows are retained, not scored as current-authorization success. No business effect written. The separate workload checks 128 valid references across two lists per arm, 64 per list, fixed deterministic nonvalid decoys. Actual response body bytes (no HTTP overhead or gzip) and observed request identifiers measured. No inference about realistic throughput.

## Results (two repeats; per-run batch)
| Matrix | Direct | Live list | Fetch-relative TTL | Issuance-relative TTL |
|---|---:|---:|---:|---:|
| Planned dispositions | 32/32 | 32/32 | 32/32 | 32/32 |
| Allowed despite ground-truth revocation | 0 | 2 | 4 | 2 |
| Holds | 8 | 18 | 16 | 16 |
| Invalid credential rejected before query | 4 | 4 | 4 | 4 |
| Final HTTP requests (excluding warm cache) | 28 | 28 | 20 | 22 |

The stale allow is a failure against current status, even when consistent with a list snapshot. Live list cannot see a revocation not yet published. The issuance-relative cache detects the changed list earlier in this sequence; after TTL neither cache continues accepting on 503. Valid cached old state permits use during a pre-deadline outage, by policy, not proof of current status.

| 128 workload checks per run | Direct | Live list | Fetch TTL | Issuance TTL |
|---|---:|---:|---:|---:|
| Allow | 128 | 128 | 128 | 128 |
| Actual HTTP requests | 128 | 128 | 2 | 2 |
| Actual response body bytes | 47,212 | 47,232 | 738 | 738 |
| Unique individual credential IDs visible to status endpoint | 128 | 0 | 0 | 0 |

Both repeat metric files are byte-identical. Fresh public-only audit after issuer exit reappraised all 128 matrix and 1,024 workload decisions at recorded historic clocks, not extra trials. See [raw first run](results/raw.json), [metrics](results/metrics.json), [repeat](results-repeat/metrics.json) and [replay](results/public-replay.json). Stable uri/index can still correlate presentations; aggregate list contents leak status patterns and source IP/timing remain visible. Two shared list URLs conceal which index was queried in this constructed request log, not robust anonymity or independent privacy evidence.

## Discussion
Use established status lists for privacy-sensitive, cacheable credential status where bounded stale information is acceptable. Use live status and explicit authority/commit sequencing for high consequence effects; even live list means latest published snapshot, not immediate revocation. This narrows scope: the issue is aligning business cutoff, independently observable truth and revocation semantics, not a missing compressed list format. Issuer-projected and SD-JWT evidence can attach existing status references. Real operators, network partitions, false witness statements, privacy and settlement remain unresolved.

## Reproduce
From pinned base repository, apply this directory. Node 22+ with npm; verify package lock, frozen hashes then:
```sh
cd research-design/token-status-list
npm ci --ignore-scripts
cd ../..
sha256sum -c research-design/token-status-list/design.sha256
node research-design/token-status-list/run.mjs run /tmp/tsl-run
node research-design/token-status-list/audit.mjs /tmp/tsl-run
cmp /tmp/tsl-run/metrics.json research-design/token-status-list/results/metrics.json
```
Runtime signatures and local ports differ, measured bytes and disposition counts matched in two runs. Audit was written after primary score, independently re-executes the pinned verifier using only public keys and recorded replies; it is not an independent implementation. No actual secrets or real records. Publication and full CI pending; no novel primitive inferred.
