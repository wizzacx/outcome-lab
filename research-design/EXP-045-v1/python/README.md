# Operator A ingress correction (EXP-045)

The frozen EXP-044 Python mapping adapter deliberately rejected JSON decimal
and exponent notation, even when the represented value was an integer.
This new standalone pre-mapping correction instead evaluates integer-valued
JSON numbers exactly, without first converting to binary floating point.

## Interface

```sh
printf '%s\n' '{"minor":2e3,"nested":[1.0,true,"2e3"]}' | python3 normalize.py
# {"minor":2000,"nested":[1,true,"2e3"]}
printf '%s\n' '{"minor":9007199254740991.000000000000000000001}' | python3 normalize.py
# null
python3 test_normalize.py
```

- Accept a UTF-8 JSON object of at most 64 KiB (65,536 bytes) on standard input; emit compact, sorted JSON or
  `null` (invalid/unrepresentable request).
- Parse both JSON integer and floating-value tokens into exact
  `decimal.Decimal`. Limit the absolute exponent to 10,000, including zero
  mantissas. Normalize only mathematically integral values within
  ±9,007,199,254,740,991. Fractional values and nonfinite constants are
  refused even when ordinary floating point would have rounded them to an
  accepted integer.
- Preserve strings, booleans, nulls, object members and array order.
  A boolean remains a boolean, never an integer. Reject duplicate decoded
  object names, malformed JSON/non-UTF-8, a non-object root, and more than
  64 nested containers counting the request object itself.
- This is the experiment's intentionally integer-only ingress policy,
  not a general JSON parser restriction or standard canonicalization
  algorithm. The deterministic local serialization is not RFC 8785 JCS.

No business vocabulary, amounts, authorization, contract, reservation or
witness semantics are inferred or mapped here. Negative normalized integers
are allowed at ingress; business validators still decide whether a given
field permits them. EXP-044 source and historical findings remain unchanged.

## Verification

The dependency-free unittest suite starts the actual command-line entrypoint
for each example. It tests whole-number lexemes, nested values, precision
traps near the safe integer bound, malformed input, duplicate escaped keys
and nesting/input limits. This is an independently written executable prototype,
not an independent external organization or full production resource-limit
assessment.
