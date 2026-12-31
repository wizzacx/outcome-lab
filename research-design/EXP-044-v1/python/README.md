# Operator A: Python relational/JSON vocabulary

This independently written adapter uses only Python's standard library, a
private SQLite file, and an independently generated private HMAC key. It does
not import any other Outcome Commons implementation. The operator listens on
loopback, under the same lab administration as the other test processes;
process, storage and key separation are not proof of independent businesses.

## Run

```sh
python3 service.py --port 8301 --db /tmp/ex044-python.sqlite
python3 smoke.py # separate disposable process; no production data
```

`GET /health` reports process availability; `GET /events` reports
`{"mapped":n,"hold":n,"total":n}`. Each completed mapping decision is written
to SQLite before successful response. An HTTP mapping event is **not** a
reservation or fulfillment. The key sits beside the DB in a separate
`.key` file (created with mode 0600); it and the database must not be
published. The HMAC is a local log integrity check, not an independent
witness signature; the operator can create authentic but false entries.

## Wire

`POST /map` consumes `mode`, `version`, `record`, optionally `profile`.
Direct mode applies an operator-authored mapping. Profile mode requires the
submitted exact approved object, then uses the data-only mapping engine.
The operator's approved files are `profile_v1.json`, `profile_v2.json`.
Unknown versions, missing/extra record fields, unsupported mappings and
non-equivalent terms produce `{"status":"hold"}`; no fallback inference.

Both paths share the canonical validation boundary: ASCII resource token,
CAD, exact action, safe nonnegative integer (Python JSON integer, not
boolean, decimal or exponent notation), strict RFC3339 whole seconds with
explicit offset, valid calendar/time and offset ≤14:00, end later than
start. `Z`, `+00:00` and `-00:00` normalize to UTC. Leap seconds and
syntactic JSON duplicates are rejected. An unknown/mutated profile is held
in profile mode; direct mode does not use a client-supplied mapping.

## Change measurement

Compare `direct_v1.py` vs `direct_v2.py` and `profile_v1.json` vs
`profile_v2.json` as operator-owned, per-vocabulary files. The shared
profile engine and shared validation must also be counted as implementation
overhead; bytes/lines are proxies, not human integration time.
No formal proof, production access control, actual business deployment,
external trust root or tenant isolation is claimed.
