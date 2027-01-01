# A vocabulary changed. Did the agreement survive?

**Local supplemental case study · 2027-01-01 · Outcome Commons · draft pending publication approval and CI.** AI-assisted research and reporting; human review, venue review and independent operator enrollment not established.

## Abstract

Can independently authored catalog mappings reach the same agreement, recover after a schema change, and detect a wrong result even when the merchant signs it? A local extension bench compared direct Python extraction and an RFC 6901 JSON Pointer profile using the same actual mutual-TLS, UBL 2.5 and in-toto evidence gates. Both classified 48/48 cases across two runs, with zero false confirmations. 48/48 public-only fresh reappraisals matched. This establishes executable trial preparation and parity on a synthetic grid, **not** independently measured effort or a new protocol gap.

## Introduction

A business button must not assume that a buyer and merchant call an asset the same thing or encode time the same way. Existing service evidence is only useful if the parties agree on what their identifiers and terms mean. The contribution here is a runnable operator extension exercise, a comparison to competent direct mapping, an exact agreement revision chain, and a generator for blinded-in-role human tasks. It does not claim that mappings or authenticated evidence are inventions.

## Background

[RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html) defines pointers to fields in JSON; the tested [python-json-pointer v3.2.0 source](https://github.com/stefankoegl/python-json-pointer/tree/v3.2.0) implements extraction. Neither pointers nor a signature settle an ambiguous business meaning. [UBL 2.5](https://docs.oasis-open.org/ubl/os-UBL-2.5/) provides document structure, [in-toto](https://github.com/in-toto/in-toto) checks signed layouts and links, and existing [TLS 1.3](https://www.rfc-editor.org/info/rfc9846/) authenticates the loopback peer. The experiment reuses these rather than introducing new signing, discovery or transport primitives.

## Methodology

The [frozen plan](PLAN.json), [source manifest](design.sha256) and local freeze commit are recorded before scoring. Two synthetic variants express a common asset under different buyer/merchant aliases and represent a window as explicit-offset timestamps or integer UTC seconds. Version 2 renames/restructures fields without changing terms; a third round changes the actual interval. The direct arm uses separate Python extraction conditions, the profile arm actual JSON Pointer resolution; both share explicitly agreed role crosswalk, strict timestamp normalization and equivalently strong policy/evidence gates. Each actor's proposal includes source and correspondence hashes; merchant re-maps its own source before accepting a signed contract. A revised agreement requires a fresh signed order, exact prior accepted contract digest, same family and immediate revision number. This checks named parent acceptance, not globally latest state.

Actual separate CLI processes use distinct Ed25519 role keys, actual TLS 1.3 pinned self-signed certificates, official UBL XSD validation, DSSE in-toto signed links, separately retrieved bytes and the shared allowlisted verifier. One administrator controls these roles. The merchant can construct and sign a deliberately wrong window, including a matching claimed artifact hash; the observer obtains these bytes over mTLS. A separate public-only verifier reconstitutes evidence after role stores and servers disappear. The fixed oracle independently checks canonical asset/window, source/crosswalk hashes, prior signatures, real statuses and portable signatures. The full verifier is shared, not independently implemented.

The plan contains 2 variants × 2 arms × 12 cases = 48 per complete run; two fresh runs overlap on one host. No additional trial is inferred from replay. Fixture cases were known to the benchmark author; the future role-separated C/D packets are different from the prewritten A/B answer. Hardware/software, dependency checksums and exact runtime are recorded in [provenance](provenance.json) and both runtime files. No AI model or paid service was used.

## Results

| Disposition or check | Direct mapping + manual layout (2 runs) | JSON Pointer + compiled layout (2 runs) |
|---|---:|---:|
| Correct decisions | 48/48 | 48/48 |
| Confirmed digital reservation records | 12 | 12 |
| Held before signing | 20 | 20 |
| Signed wrong parent refused | 4 | 4 |
| Signed wrong-window result invalid | 4 | 4 |
| Merchant-only evidence unknown | 4 | 4 |
| Actual HTTP 404 not observed | 4 | 4 |
| False confirmation | 0 | 0 |
| Actual HTTP 200 | 16 | 16 |
| Actual HTTP 404 | 4 | 4 |
| Schema-valid XML documents | 72 | 72 |
| Public-only fresh reappraisals | 24/24 | 24/24 |

Both arms normalize matched terms in 12 paired successful revision comparisons across two repeats (including initial acceptance). Of these, 4 paired schema revisions preserve the asset and UTC window despite changed source digests and 4 paired term revisions change the window and bind the exact preceding agreement. All 8 wrong-parent cases contain a fresh valid owner signature and are rejected before merchant acceptance. All 8 wrong-window outcomes carry valid merchant and witness links and matching actual HTTP bytes; the domain predicate correctly rejects them. 144 schema-valid XML documents include semantically wrong cases, illustrating structure is insufficient.

Each repeat's audited metrics are byte-identical, SHA-256 `886e636c7b9a93cc682bddc014ee24abb698a287fdde25f24d35ff54fa414a23`; each public reappraisal list SHA-256 `c844c3a29c608a3823a315102fcd5b47bdb8d8f1081b48b484d187dd044850bc`. [Aggregate machine-readable summary](summary.json), [run 1](results/metrics.json), [run 2](results-repeat/metrics.json), signed artifact traces and calls are preserved. Actual scored execution wall-clock durations were 176.638 s and 174.875 s, with overlap. CLI/runtime durations are observations about these local runs, not operator labor or performance gains.

## Limitations / threats to validity

The two arms deliberately share normalization, agreed crosswalk, trust and verification. Both reference implementations were written before scoring, two repeats reuse constructed cases, and role processes share a host/administrator. No independent operators, external service, business reservation DB, physical handover, actual payment, production PKI, confidentiality or independent human integration timing. The named parent is authenticated; no global latest-version, concurrency or rollback guarantee follows. A digest is not proof of meaning; the oracle and shared correspondence are trust assumptions. No statistical population or novelty claim is justified. The time measurements are descriptive and overlapping. A 404 is an observation at that request, not perpetual non-delivery.

## Discussion and next experiment

The result is parity. An existing general mapping mechanism and direct code both support this synthetic scenario. No foundational gap or reduction in integration friction is demonstrated. The next meaningful test is independent operators, not more easy prebuilt CLI runs: use [the separate task packet generator](operator-study/README.md), with new C/D role-specific vocabularies, withheld schema and term changes, explicit ambiguity, the same trust gate and per-role active/waiting/assist records. The reviewer keeps the generated seed and expected labels until after completion. Consent, genuinely separate administration and a common timebox are required. If established approaches match or beat the profile on independently observed outcomes and integration work, retain the negative result.

## Reproduce

In a clone of the pinned base repository, apply this supplemental source directory. Install Python 3.12 and pinned dependencies:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r research-design/held-out-vocab/requirements.txt
curl -fsSL https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.zip -o /tmp/ubl25.zip
echo '5c90bbd9380cb9a3acf7aa357722c13fc61c1fff63cbf3f3b9649b91bef53f5d  /tmp/ubl25.zip' | sha256sum -c -
unzip -q /tmp/ubl25.zip 'os-UBL-2.5/xsd/*' -d /tmp/ubl25
S=/tmp/ubl25/os-UBL-2.5/xsd/maindoc
sha256sum -c research-design/held-out-vocab/design.sha256
python research-design/held-out-vocab/run.py --schemas "$S" --output /tmp/heldout-run
python research-design/held-out-vocab/audit.py /tmp/heldout-run --schemas "$S"
cmp /tmp/heldout-run/metrics.json research-design/held-out-vocab/results/metrics.json
cmp /tmp/heldout-run/public-replay.json research-design/held-out-vocab/results/public-replay.json
```

Rerun on fresh local role keys; certificate/signature material and wall times naturally vary. Layouts expire; fresh current verification requires fresh evidence. The original frozen source and public role artifacts are retained, not reconstructed. No private role key, address, bearer token, personal record or proprietary source was exported.

## Artifact checklist

| Item | Status |
|---|---|
| Plan, fixtures, comparator, freeze | Yes, local freeze commit |
| Raw actual cases, configs and hardware | Yes, both local runs |
| Recomputed metric and public replay | Yes, actual upstream verifier |
| Negative/control outcomes | Yes, all fixed cases |
| Real independent business or worker timing | No, not performed |
| Independent implementation of full verifier | No, shared verifier |
| External publication, CI, venue peer review | Pending / not performed |

### Separate unscored operator packet sanity check

A disposable generated C/D packet was checked using reviewer-only reference answers, not participant work. Both blank starter arms held before mapping; the generated reference produced 24/24 role/stage normalizations and four ambiguity holds (12 starter/ambiguity holds total). A further end-to-end unscored smoke used role-specific starter copies with only that role's authored reference extraction, and a blank-mapping reviewer. C direct and D pointer arms both completed initial, schema revision and term revision, 6/6 total actual mTLS 200/confirmed. See [separate raw smoke observations](operator-study/smoke-transport.json) and [runner](operator-study/smoke_transport.py). These are readiness checks, never added to the 96 scored cases. The generated sample seed and reviewer answers are not included in the report or distributed to a participant. A fresh seed is required for an actual consenting trial.
