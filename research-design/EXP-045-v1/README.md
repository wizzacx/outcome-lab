# Exact integer semantics before mapping

The first trial identified false holds for integral decimal/exponent spellings.
The naive existing jq conversion path also rounded a fractional precision trap
into an apparent integer. The correction uses independent exact parsers and
preserves JSON Schema integer semantics; all transformations benefit. Duplicate
decoded names, unsafe or fractional inputs cannot be normalized into authority.
This is a restricted integer-valued transaction profile, not general JSON or JCS.

From repository root with Python 3.12, Node 24 and jq:

```sh
python research-design/EXP-045-v1/python/test_normalize.py
node --test research-design/EXP-045-v1/node/smoke.test.mjs
python research-design/EXP-045-v1/run.py --output /tmp/outcome45-new
python tools/exact_ingress_evidence.py /tmp/outcome45-new/trace.json
```

See [formal case](../../case-studies/EXP-045-v1/index.md), design freeze Git commit
`67980dc56855a09aa8ffdff0d90d0dd951774148`. The formal comparison only tests
agreement and requests no effects. The subsequent reusable Python receiver
adds scalar Unicode validation and an exact ingress check only for approved-map
reservation profiles. The [post-score receiver trace](post-score/receiver-regression.json)
records an actual PostgreSQL booking with exact decimal input, refusal of a precision
trap and a duplicate key, and safe canonical retry. Reproduce that regression with
the EXP-043 requirements installed:

```sh
python tools/ingress_receiver_regression.py /tmp/outcome45-receiver.json
python tools/ingress_receiver_regression.py --audit /tmp/outcome45-receiver.json
```

No independently administered business, production identity or physical evidence is
established. Preserve the initial negative results; do not backfill scores.
