# EPCIS pickup/return custody: paired fixture and SHACL interoperability
**2027-01-02 · Local supplement · AI-assisted research · No physical handover, independent administration, or peer review.**

## Finding
GS1 already represents possession transfers with serialized returnable asset identifiers and an accepting event with source/destination possessing-party endpoints. A booking still is not evidence of physical pickup. A distinct finding is that the published EPCIS 2.0.1 SHACL shape graph, and the verified current GS1 GitHub source, contain structural references that prevent two actual SHACL engines from loading it. A narrow candidate correction restores loading but does not establish full semantic conformance.

## Prior art
[GS1 EPCIS 2.0.1 normative artifacts](https://ref.gs1.org/standards/epcis/artefacts), [Core Business Vocabulary](https://ref.gs1.org/cbv/BizStep), [official source/destination example](https://ref.gs1.org/docs/epcis/examples/example-type-source_or_destination_measurement_biz_transaction.jsonld), [W3C SHACL](https://www.w3.org/TR/shacl/#node-shapes), and [OpenEPCIS test resources](https://github.com/openepcis/openepcis-test-resources/tree/1e788bde6b9bc6e8e540c80854e691a4a47004ac) are existing standards and tooling. GRAI is an established identifier for returnable/rental equipment; custody is not ownership. The [existing GS1 SHACL improvement issue #282](https://github.com/gs1/EPCIS/issues/282) already requests shape validation; do not suggest a duplicate generic issue or claim its maintainers reviewed our work.

## Method
The [initial frozen design](initial/PLAN.json) and [source](initial/) attempted official JSON Schema, XSD and SHACL alongside full in-toto 3.1 and UBL 2.5. The first signed JSON custody event hit a PySHACL shape loading error. [Original partial observations](diagnostics/original-aborted.txt) are **not scored**. A separately frozen [revised design](MATRIX-REVISION.md) narrows the completed comparison to JSON Schema / XSD and the contract-derived predicate; official SHACL is blocked, not marked valid. Each run covers 14 fixed scenarios × three arms: direct signed normalized observation, EPCIS JSON-LD, EPCIS XML. Actual separately executed merchant and witness commands use separate ephemeral role keys, signed in-toto layouts and actual HTTP response bytes from a fixture source process outside the receiver database. All roles share one administrator. The agreed signed contract binds asset, read point, purchase-order reference, seller/buyer and absolute pickup/return windows. UBL binds order and response. Merchant-only evidence, unknown source, and pickup-only remain distinct from completion; explicit cancellation is not a fabricated event. No actual physical scan or delivery.

## Results: revised matrix
| Per arm, two fresh runs | Direct | EPCIS JSON | EPCIS XML |
| --- | ---: | ---: | ---: |
| Expected dispositions | 28/28 | 28/28 | 28/28 |
| Confirmed pickup and return | 2 | 2 | 2 |
| Pickup only | 2 | 2 | 2 |
| Invalid | 16 | 16 | 16 |
| Unknown | 4 | 4 | 4 |
| Not observed (HTTP 404) | 2 | 2 | 2 |
| Canceled | 2 | 2 | 2 |
| False confirmations | 0 | 0 | 0 |
| UBL docs schema-valid | 74/74 | 74/74 | 74/74 |
| EPCIS schema-valid after signed gates | N/A | 16/16 JSON Schema | 16/16 XSD |
| Pickup-and-return fixture body bytes | 692 | 2,034 | 2,218 |

[First run](results/metrics.json) and [repeat](results-repeat/metrics.json) are byte-identical. Each arm recorded 20 genuine local HTTP 200 responses and two 404s across repeats. Signed wrong asset/site/window/party/reference, reversed return ordering, wrong witness and tampered observation are rejected; seller-only remains unknown. Public-only reappraisal 42/42 per run reconstructs exact artifacts using public role keys and the unexpired synthetic layout, not independent implementation or additional trials. Schema-valid records can be semantically wrong. Direct signed evidence matches EPCIS classifications and is smaller here; no integration-friction advantage or novel mechanism demonstrated.

## SHACL interoperability defect and candidate repair
The [GS1 distributed shapes](https://ref.gs1.org/standards/epcis/2.0.1/epcis-shacl.ttl) SHA-256 is pinned in [versions](diagnostics/versions.json). Both this artifact and verified [GS1 source at commit 6f714682](https://github.com/gs1/EPCIS/blob/6f71468231838e424bb5dfa836e006e8dc69615c/Ontology/EPCIS-SHACL.ttl) have 21 path-bearing shapes explicitly declared NodeShape; 58 sh:node references target path-bearing shapes, and one sh:property targets a non-path node shape. PySHACL 0.30.1 and 0.40.2 reject the official graph with ShapeLoadError; Apache Jena 6.4.0 rejects it with ShaclParseException (exit 2). This is a shapes-graph load failure, not a rental-event validation failure or a security vulnerability.

The [structural repair generator](structural_repair.py) preserves all unrelated triples and makes 80 narrow replacements (21 types, 58 node-to-property edges, one property-to-node edge). The first candidate with 79 replacements still failed Jena parsing. The second loads in both engines, accepts the matching rental graph and rejects the graph with eventTime removed. Shape syntax corrected, **not an official patch or proof of unchanged semantics**. See [candidate v2 controls](diagnostics/shacl-v2-results.json) and [Jena reports](diagnostics/).

An exploratory 47-document corpus uses all 46 JSON Capture/Documents from the pinned OpenEPCIS test resource checkout plus the official GS1 source/destination example. All 47 pass JSON Schema. With the candidate master shapes, both PySHACL and Jena load and agree on all 47 dispositions: 21 conform, 26 do not conform. The official example fails a quantity datatype constraint (double vs decimal). One converted RDF graph differs between current RDFLib main and Jena; no inference beyond that recorded comparison. These are not labeled SHACL gold cases; the candidate restores a testable baseline and explicitly exposes remaining work. [Corpus rows](diagnostics/corpus.json), [summary](diagnostics/corpus-summary.json), [official example report](diagnostics/official-example-after-repair.txt).

An apparent JSON-LD type alias problem in installed RDFLib 7.1.4 and 7.6.0 was checked against Jena and [current RDFLib main](https://github.com/RDFLib/rdflib/tree/9a16730d549308b23c592a5aa3c62bd3c3069e70): the main checkout correctly maps all four possession-type triples and the business-transaction type, and the minimal context reproducer now passes. Do **not** file a duplicate RDFLib issue. [Context regression](diagnostics/context-regression.txt).

## Concrete contribution candidates
- [Paired JSON/XML rental fixture](fixtures/) uses one serialized returnable asset, two accepting events with reversed possessing-party endpoints, and a common purchase-order reference. Normative JSON Schema and XSD checks pass; normalized values agree. OpenEPCIS's pinned 2.0 fixture inventory contains possessing_party and GRAI examples, but no accepting, rental, pickup, handover or returning literals. This is a focused additional custody lifecycle example, not a claim of new EPCIS semantics. Actual OpenEPCIS [Event Sentry](https://github.com/openepcis/openepcis-event-sentry/tree/fe0a043c35fca81284a813fd793de2657165b380) validation passed its 13 upstream tests and four local test controls; AJV emitted missing URI/date-time format warnings, so the Python official schema format checker was also used. Actual resource list generator and ResourceFinder source discover and match the new pair. Full upstream Maven build and converter roundtrip were not executed.
- GS1 #282 is a relevant existing venue for structural repair reproduction and positive/negative controls; see [review candidate](UPSTREAM-CANDIDATE.md). Any upstream submission needs owner approval and maintainer review. No contribution was posted. No upstream endorsement.

## Reproduce
From this directory, install pinned Python dependencies. Obtain exact normative files named in the gs1-2.0.1.sha256 manifest from the [GS1 artifacts page](https://ref.gs1.org/standards/epcis/artefacts) and verify in that download directory. Obtain [UBL 2.5 official archive](https://docs.oasis-open.org/ubl/os-UBL-2.5/UBL-2.5.zip) and verify version/hash in diagnostics. Then:

~~~sh
python -m pip install -r requirements.txt
sha256sum -c revised-design.sha256
python run.py --epcis /path/to/gs1 --ubl /path/to/os-UBL-2.5/xsd/maindoc --output /tmp/custody-run
python audit.py /tmp/custody-run --epcis /path/to/gs1 --ubl /path/to/os-UBL-2.5/xsd/maindoc
cmp /tmp/custody-run/metrics.json results/metrics.json
python structural_repair.py /path/to/EPCIS-SHACL.ttl /tmp/candidate-shapes.ttl --patch /tmp/candidate.patch
~~~

The initial frozen failed runner is retained in initial/; copy its source into a disposable checkout of this directory (preserving directory structure) to reproduce the abort. The shape/corpus probes are separately frozen in [plans](SHACL-ADVERSARIAL-PLAN.md) and [corpus](CORPUS-PLAN.md). No GS1 normative artifact or altered full shapes file is vendored; fetch and hash the actual source before generating the diff. Public artifacts contain disposable synthetic keys only in public form. No claims of physical custody, general standards certification, production safety or independent business adoption.

For upstream-specific controls, use the exact source checkouts and versions in diagnostics/versions.json. Run Event Sentry's existing test suite with the additional contribution/rental-custody.test.js copied to its test directory (set RENTAL_JSON and GS1_JSON_SCHEMA to the respective local files). For test-resources, copy the pair to the matching directories and run its own scripts/generate-file-list.sh. contribution/ResourcePairSmoke.java exercises the unmodified ResourceFinder and actual EPCIS constants using Java 21 compiler module and commons-lang3 3.22.0 (from the Jena distribution). No change to upstream code was needed for that pair.

The corpus script uses current RDFLib main as a source import, PySHACL 0.40.2 and Jena 6.4.0; run with the pinned fixture checkout still unmodified, the official example downloaded locally, GS1 normative inputs, and a locally generated candidate master shapes file. The 47 rows are exploratory, not a conformance suite; no empty/null gold labels. See corpus.py --help for explicit paths. Use the actual Jena command on the matching and missing-eventTime graph controls and preserve the independent reports.
