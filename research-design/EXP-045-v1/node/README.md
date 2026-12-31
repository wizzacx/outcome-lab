# Independent Node exact-integer JSON ingress (EXP-045)

This adapter normalizes wire representation only, without consulting the Python implementation. It does not interpret resource identifiers, monetary meaning, business actions, authorization or fulfillment.

```sh
printf '%s' '{"minor":2000.0,"other":2e3}' | node normalize.mjs
# {"minor":2000,"other":2000}
node --test smoke.test.mjs
```

The parser reads exactly one UTF-8 JSON object, accepts mathematically integral JSON number lexemes within the shared safe range (±9,007,199,254,740,991), canonicalizes them to decimal integer notation, and preserves booleans and strings. It checks the decimal coefficient, fractional digit count and exponent using string arithmetic before converting any coefficient to a JavaScript number. BigInt is used only after bounding the normalized coefficient to at most sixteen decimal digits. A near-maximum fractional lexeme is rejected rather than rounded to a valid integer.

The output uses deterministic UTF-16 member ordering, no extra whitespace, standard JSON strings and canonical integer forms; this is a strict integer-only ingress profile, not a general RFC 8785 implementation. Duplicate names, including escaped aliases, malformed JSON, non-UTF-8, unpaired surrogate escapes, unsafe values, non-integral numbers, non-object roots and excessive depth/input/exponent fail closed with `null`. Limits are 65,536 UTF-8 bytes, 64 nested containers including the root, absolute exponent at most 10,000 (even for zero). Requests outside these limits require a different explicitly negotiated profile.

Actual independent CLI smoke: 15 accepted, 31 refused, on Node v24.24.0. Cases include exact safe maximum via exponent/scale, decimal and exponent aliases, precision traps that floating point rounds to integers, underflow, duplicate aliases, invalid JSON and resource boundaries. No changes were made to EXP-044. This local parser does not establish standards-wide conformance, organizational independence, or lower integration friction.
