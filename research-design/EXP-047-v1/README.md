# EXP-047 preliminary actual upstream OAuth2 result

Run the frozen design with Ory Hydra's official free v2.3.0 SQLite Linux
64-bit release. Release tag commit ee8c339ddada3a42529c0416897abc32bad03bbb,
Apache-2.0. These are temporary local synthetic tests; this is **not** a
production OAuth security assessment, RAR integration or human delegation.
No business transaction or independent operator took part.

## Reproduce

```sh
mkdir -p /tmp/outcome-hydra-exp047
cd /tmp/outcome-hydra-exp047
curl -fLO https://github.com/ory/hydra/releases/download/v2.3.0/hydra_2.3.0-linux_sqlite_64bit.tar.gz
curl -fLO https://github.com/ory/hydra/releases/download/v2.3.0/checksums.txt
grep 'hydra_2.3.0-linux_sqlite_64bit.tar.gz$' checksums.txt | sha256sum -c -
tar xzf hydra_2.3.0-linux_sqlite_64bit.tar.gz hydra LICENSE
./hydra version
# From this experiment directory, using Python 3.12 and PyJWT 2.13.0 with crypto:
sha256sum -c design.sha256
python3 run.py --hydra /tmp/outcome-hydra-exp047/hydra --out NEW_RESULTS
```

Release archive SHA256 9a05dca5076427d18f6a57bc58542c75989a0e37a605c85962ffc8a7cc3ba707
matches the vendor's checksums.txt. Binary SHA256
d34aa4c8f89ca0cf70d29a37506041c542c8351e5852e5a2dcc206134ddac127,
verified by harness before execution. No signature verification of vendor
checksum was performed; this is checksum-based provenance, not stronger
supply-chain assurance. The dev server binds both ports to loopback, opts
out of telemetry and uses an ephemeral in-memory datastore. Production
deployment requires TLS, protected introspection and appropriate issuer
administration. Current introspection endpoint is Hydra's admin interface,
not an external unauthenticated resource-server deployment.

Unscored setup probe: first signing key generation exceeded a two-second
timeout, causing server_error; repeated smoke using a 20-second timeout
succeeded. Frozen run uses 30 seconds and includes actual expiry wait and
server termination. PLAN.md/run.py SHA-256 frozen before scoring and checked
after. No retuning after the scored run.

## Measured observations

| Case | Static JWT policy | Live introspection + policy |
|---|---|---|
| Valid | allow | allow |
| Unknown | deny | deny |
| Tampered | deny | deny |
| Wrong scope | deny | deny |
| Wrong audience | deny | deny |
| Revoked, unexpired | allow | deny |
| Expired | deny | deny |
| Fresh token, issuer stopped | allow | hold |

8/8 planned pairs observed. Static comparator produced three allows and live
policy one allow, six denies, one hold. Revocation HTTP 200 did not itself
prove revocation; the same token digest was introspected before (active true)
and after (active false). Wrong-scope and wrong-audience tokens remained
active; resource policy separately rejected them. Outage was real process
termination, not a simulated status; introspection had no HTTP response.
Existing OAuth2 solves this narrow revocation primitive, rather than
establishing a new protocol. Do not confuse a live policy decision with an
atomic external resource effect. Offline comparator intentionally cannot
know server-side state; it is a real signature/claims check, not an
alternative live-token revocation system.

Sixteen HTTP interactions (including one transport error) captured in
results/raw-http.jsonl. Response text preserved except credential substrings
at issuance/registration replaced by SHA-256 markers. Public JWKs only.
Token digests bind case records; token values are intentionally withheld.
Consequently static signature validation must be reproduced in a fresh run,
not asserted to be independently re-verifiable from saved token digests.
Results are eight fixed cases, not production rates or evidence of security
against arbitrary adversaries. No independent administration, real end-user
identity/delegation, actual settlement, race between authority check and real
effect, or durable restart on the in-memory database tested.

## Suggested architecture change

Add an explicit resource-side live authority check before accepting a merchant
commitment or effect, validate exact scope/client/resource/audience, and keep
outages explicit held state. Next test should connect established OAuth to
the durable merchant/receiver path (including rechecking after interruption),
test revocation races and time-of-check/commit boundary, and use independently
administered issuers and resource systems. Preserve the existing static-signed
grant as complementary integrity/binding check, not as revocation truth.
