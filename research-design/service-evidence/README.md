# Existing UBL + in-toto service lifecycle composition

**Result: no measured correctness or wire-size advantage for a new profile.** Actual existing UBL 2.5 documents and upstream in-toto 3.1 signed evidence distinguish local digital delivery from mere claims when bound to a known contract. The remaining question is independent operational evidence and the effort of agreeing on service-specific semantics, not an additional signature format.

## Methods

A prior [AEP v1.0.3 fit audit](../aep-fit-gap/README.md) found no truthful shipment-shaped record for any of 48 local equipment bookings. On Jan 1 the upstream main and listed tags were unchanged; v1.0.3 remains the latest listed tag. AEP already defines portable signed lifecycle and dispute evidence and documents the limitation for services. This study is a **complementary existing-standard composition**, not an AEP implementation, extension, replacement or conformance test. We used the official OASIS UBL 2.5 XSD ZIP (checksum in provenance), the actual existing in-toto 3.1 verification engine and existing Ed25519/DSSE signatures.

The buyer signs the agreed contract-specific in-toto policy before the provider command. UBL Order and OrderResponse represent a local accepted order claim; the merchant process signs linked contract, order and response documents and a claim of completion. A separate witness command with a distinct key obtains actual artifact bytes through a separately running local HTTP delivery service and signs its actual observed status, retrieved bytes and a schema-valid ReceiptAdvice. For a missing artifact, an actual HTTP 404 is recorded and a zero-quantity receipt claim created. The adapter enforces the bound agreed contract, actual signed document hashes, order/reference matches, role identity, expiry, valid XSD, matching receipt and observed bytes, then directly checks the agreed domain predicate. Seller completion is never sufficient. Domain one is actual normalized strings; domain two is a synthetic local token whose receipt can be observed, **not equipment handover, physical possession or legal custody**.

Both arms use an individually authored manual in-toto policy or locally compiled typed policy, with the same full signature and link mechanism and same semantic appraiser. Their signed policies are byte-identical: compilation just removes repetitious layout construction, not semantic integration. This is a deliberately strong comparator, not a comparison against a schema-only or task-completed check. No independent administrator, identity service, payment or real customer is used. The mock lifecycle states not-due and canceled are part of an already agreed signed fixture; they do not establish legal cancellation. No-show means one attempted local HTTP read yielded 404, not proof that a business failed to deliver in a real reservation window.

Initial 40 paired cases (10 modes, two domains, two repeats) yielded 40/40 each. We retained that [initial design and result](initial/) and then strengthened the adapter's direct trusted agreement content and expiry checks, adding actual wrong-agreement and expired-layout controls before expanded scoring. Both revisions were content-hashed before their respective runs, not externally preregistered. Revised design: 12 modes × 2 domains × 2 repetitions, repeated in two complete fresh executions with fresh keys and subprocesses. All 96 paired cases/192 decisions included. Modes: observed correct delivery, not due, canceled, missing HTTP artifact, seller-only claim, post-signature tampering, wrong order reference, signed contradictory receipt, wrong witness, wrong artifact, wrong agreement and expired layout. Source and exact configuration in [PLAN.json](PLAN.json), [provenance.json](provenance.json) and [design.sha256](design.sha256). Archived signatures, actual request logs, binding and metrics independently rechecked by audit.py; fresh in-toto rerun needed for live expiry verification.

## Results

Stable metrics exactly matched across the two revised runs; no case excluded. All 264/264 XML documents were schema-valid, **including semantically invalid documents**; structure alone cannot establish fulfillment.

| Observed across both revised runs | Manual composition | Compiled profile |
|---|---:|---:|
| Correct dispositions | 96/96 | 96/96 |
| Actual observed local delivery confirmed | 8 | 8 |
| False confirmations | 0 | 0 |
| Invalid evidence/agreement refused | 56 | 56 |
| Seller-only evidence unknown | 8 | 8 |
| Not observed (HTTP 404) | 8 | 8 |
| Not due (agreed fixture) | 8 | 8 |
| Canceled (agreed fixture) | 8 | 8 |
| Median signed policy bytes | 2,920 | 2,920 |
| Median policy + evidence bundle bytes | 8,412 | 8,412 |
| Median local verification time (µs) | 4,565 | 3,796.5 |

The signed policy objects were byte-identical in 96/96 paired cases. The wire-size proxy sums compact serialized policy, link records and current evidence file bytes; HTTP/TLS framing excluded. Arm order was fixed manual then compiled on identical data, so timing is descriptive and confounded by warm caches, **not a speedup or statistical comparison**. Upstream warns that actual commands differ from the empty layout expected-command list; command matching is advisory in in-toto, and this test appraises actual signed bytes and pinned roles rather than asserting trusted code measured remotely. The appraiser intentionally ignores self-reported seller completion. No human onboarding time or business integration effort was measured; identical policy bytes and decisions invalidate a claimed additional correctness or wire-size primitive on these cases. The 96 paired cases are a constructed grid, not 96 independent customer transactions or a population-risk estimate.

- First revised run: [raw signed traces](results/trace.json), [rows](results/rows.json), [metrics](results/metrics.json), [runtime](results/runtime.json).
- Fresh revised repeat: [trace](results-repeat/trace.json), [rows](results-repeat/rows.json), [metrics](results-repeat/metrics.json), [runtime](results-repeat/runtime.json).
- [Historical initial run](initial/results/) is retained. No signing secrets, user records, actual goods, or real transaction funds are included.

## Decision and next gate

Reuse UBL documents and actual in-toto linked evidence; a typed agreement can generate the same signed policy. A claim of foundational necessity remains unsupported. AEP's announced service support, independent credentials and custody evidence, multi-party disagreement and portable semantics still require genuine consenting operators. Compare a manually composed stack with the profile in a predeclared blinded human onboarding/revision test. The local receipt does not prove physical transfer; an independent witness or suitably trusted sensor/receipt must supply domain-specific observations whose limitations are disclosed. No new cryptographic format is indicated by the current results.

## Reproduction

From repository root (Python 3.12, isolated virtual environment):
```sh
python -m pip install -r infrastructure/contract-requirements.txt lxml==6.1.1
curl -fL https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.zip -o /tmp/ubl-25.zip
echo '5c90bbd9380cb9a3acf7aa357722c13fc61c1fff63cbf3f3b9649b91bef53f5d  /tmp/ubl-25.zip' | sha256sum -c -
unzip -q /tmp/ubl-25.zip 'os-UBL-2.5/xsd/*' -d /tmp/ubl-25
sha256sum -c research-design/service-evidence/design.sha256
sha256sum -c research-design/service-evidence/artifacts.sha256
python research-design/service-evidence/run.py --schemas /tmp/ubl-25/os-UBL-2.5/xsd/maindoc --output /tmp/oc-service-fresh
python research-design/service-evidence/audit.py /tmp/oc-service-fresh --schemas /tmp/ubl-25/os-UBL-2.5/xsd/maindoc
cmp /tmp/oc-service-fresh/metrics.json research-design/service-evidence/results/metrics.json
```

Primary sources: [OASIS UBL 2.5](https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.html); [in-toto 3.1.0 verification source](https://github.com/in-toto/in-toto/blob/c82fe5d21aaa61c7f1a213db20a46f10bb3f411a/in_toto/verifylib.py); [AEP 1.0.3](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/tree/5b2c29beaa5a76e252554a6115319c19526a1cc6), service format issues [#20](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/issues/20) and [#65](https://github.com/A-Comm-Tech/a-comm-evidence-protocol/issues/65). AI-assisted experimental authoring; not externally reviewed, independently replicated, standards-certified or assessed as a real business outcome.
