# Two-operator self-serve handoff

**Question:** Can a consenting buyer, merchant and independent reviewer carry out a narrowly scoped UBL/in-toto service handoff using distinct key custody and a private authenticated connection, without sharing credentials or provider databases?

This makes the independent operator trial executable. It does not substitute a synthetic rehearsal for actual independent operations. The [self-serve quickstart](QUICKSTART.md), [unmeasured human trial record](trial-record-template.json) and earlier [trial design](../durable-revocation-workflow/OPERATOR-TRIAL-PLAN.md) are the next operational gate.

## Method

A buyer and merchant each generate private signing and TLS keys and exchange public identity files and certificate fingerprints only. Buyer separately holds owner and observer signing keys; merchant has its own distinct key. The verifier takes separately pinned public identities, signed UBL order, order response, exact contract and in-toto linked evidence. The signed layout must equal the locally regenerated allowlisted policy before processing; arbitrary inspection commands are not accepted. The merchant actually normalizes input strings or generates a synthetic custody token and signs the exact expected artifact digest. It serves only that order's artifact through a real TLSv1.3 server requiring the pinned client certificate. The buyer independently obtains actual bytes using a mutually authenticated connection; normal TLS verification, hostname validation, exact certificate pin and no redirect. The witness signs its actual HTTP status, received bytes, peer certificate fingerprint and UBL receipt. The reviewer runs a separate CLI process with only explicit public artifact paths, validates actual official UBL 2.5 XML schemas, authenticates in-toto layout and links through the actual existing verifier, compares the received digest with the seller's signed digest and derives the predicate from the agreed contract. Library-produced links attest observed bytes, not a measured arbitrary code execution. No model involved.

Because this is a local rehearsal, distinct role directories and keys are created in a shared administrator's temporary workspace. The TLS certs use explicitly pinned, self-signed sandbox trust anchors and expiration, not a production PKI. The test harness already knows both pins; in an independent trial each operator verifies a peer identity via a separate authenticated channel. The buyer's witness shares buyer administration; a separate reviewer checks the witness's assertions, not an independent physical sensor. No production access-control, private data, paid service, settlement or real business used.

Two domains: digital normalization and synthetic token transfer (not actual physical custody). Ten modes: correct observed artifact, provider-only claim, wrong bytes after merchant signature, actual authorized HTTP404, rogue server cert, client lacking cert, post-signature evidence tampering, wrong public identity fingerprint, mutated agreed contract, wrong witness signing key. Each domain/case repeated twice, alternating manual/compiled known-equivalent layout generation within rehearsal. Two fresh 40-case runs with independent ephemeral keys and subprocesses, overlapping on one computer; primary metrics are explicit decisions rather than timing. This is **not** a new equal-comparator study or human onboarding experiment. Source and design hashed before scoring; exact CLI workflow tested first in an unscored smoke. The rehearsal starts from user-chosen synthetic terms, not a prewritten answer report. The test's expected dispositions are confined to the harness/audit.

Raw artifacts consist of public role identity and certificates, actual generated XML, signed layouts and links, observed artifact bytes, CLI outputs and actual resource server output. No private signing/TLS key is archived or included in exchange directories. The offline audit independently checks public signatures and raw byte binding, schema validation, actual server request status and peer cert and refusal cases. Archived signatures authenticate assertions, not actual remote authority forever. Fresh rerun needed for unexpired layout and live TLS validation.

## Results

Both complete runs yielded identical stable metrics. Across 80 constructed local cases:

| Actual observed result | Count |
|---|---:|
| Correct dispositions | 80/80 |
| Confirmed digital or synthetic token receipt | 8 |
| Provider-only evidence unknown | 8 |
| Wrong artifact / tampered evidence / foreign witness refused | 24 |
| Actual artifact not observed (HTTP 404) | 8 |
| Wrong TLS peer / missing client certificate refused | 16 |
| Wrong public identity pin / altered agreement refused | 16 |
| False confirmations | 0 |
| Official XSD validated XML documents | 192/192 |
| Actual mutually authenticated HTTP requests | 40 (32 HTTP 200, 8 HTTP 404) |

All 16 unauthenticated/wrong-server certificate cases yielded no signed observation, and the actual server recorded no authorized request. All 16 wrongly pinned or altered agreement cases were refused; no purchase or real service action was entered. For an unavailable artifact, the buyer observed a real 404 and did not convert that into permanent failure of service. Merchant-only evidence remained unknown. A signed witness's artifact bytes that contradicted the merchant's digest or trusted domain predicate were refused. Only explicitly observed local digital results or synthetic token bytes were confirmed. Full schema validation alone cannot establish semantics or external truth.

A post-score portable verification exercise reconstructs each non-trust-refused archived bundle into a new temporary directory with **public artifacts only**, after the role keys and delivery servers are gone. The reviewer actually re-runs the existing verifier while the signed layout remains current. The 64 fresh public-only appraisals (32 per run) preserve all applicable results, with transport refusal correctly becoming unknown due to missing observation. This is a separate replay, not 64 additional business trials or an independent implementation. It confirms the reviewer need not possess role private files or the merchant's live database to appraise the delivered bytes and witness claim.

The public-package byte count includes the two role public identities/certificates, signed agreement/layout, response, link and observation files. Median across the eight valid cases was 10,037.5 bytes; provider-only median 7,582 bytes. Median sum of CLI command wall time for valid cases was 4,737.3555 ms (includes key generation, subprocess startup, schema compilation and TLS calls; overlapping runs on one host). These are descriptive local machine measurements, **not human onboarding time or production performance**. No participant has supplied a human integration record.

[First run](results/) · [repeat](results-repeat/) · [exact raw metrics](results/metrics.json) · [raw role exchange and CLI traces](results/trace.json) · [public-only replay](results/public-replay.json) · [environment and source provenance](provenance.json).

## Decision and remaining gate

Use actual TLS 1.3, [RFC 9846](https://www.rfc-editor.org/info/rfc9846/), Python's [SSLContext certificate verification](https://docs.python.org/3.12/library/ssl.html), [OASIS UBL 2.5](https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.html), and existing [in-toto signed layouts/links](https://in-toto.io/docs/getting-started/) instead of another transport or evidence primitive. The explicit out-of-band pins are a sandbox trust setup; production trust/rotation/revocation, authenticated authorization and consent, network operations, private business data/certificate disclosure, external organization independence and real physical observations are not established. Current signed layouts bind full contract and observed bytes. Minimizing disclosure without losing the ability to verify agreed predicates remains an open research gate.

Actual independently administered operators can follow the [quickstart](QUICKSTART.md) and collect [human measurements](trial-record-template.json) from a randomized manual/compiled onboarding/revision trial. The appraiser supports only two synthetic domains and cannot be presented as a generic production commerce service. No external participant recruited or enrolled. AI-assisted experimental authoring, no peer or independent security review.

## Reproduce

Follow the dependency and pinned official UBL archive setup from the quickstart. From repository root:

```sh
sha256sum -c research-design/operator-handoff/design.sha256
sha256sum -c research-design/operator-handoff/artifacts.sha256
python research-design/operator-handoff/run.py --schemas "$SCHEMAS" --output /tmp/oc-operator-new
python research-design/operator-handoff/audit.py /tmp/oc-operator-new --schemas "$SCHEMAS"
cmp /tmp/oc-operator-new/metrics.json research-design/operator-handoff/results/metrics.json
python research-design/operator-handoff/replay_public.py /tmp/oc-operator-new --schemas "$SCHEMAS" --output /tmp/oc-operator-new/public-replay.json
cmp /tmp/oc-operator-new/public-replay.json research-design/operator-handoff/results/public-replay.json
```

The archived signed layouts and certs expire intentionally; rerun to verify current authorization and actual TLS, rather than hide expiry or treat historical evidence as permission. Historical public-only audit verifies original recorded signatures and facts without pretending expired evidence is current authority.
