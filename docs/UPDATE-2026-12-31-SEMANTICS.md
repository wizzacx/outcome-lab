# Research update: independent ontologies, shared transaction meaning

**December 31, 2026 | EXP-043**

## What changed

Separate the business's internal representation from the transaction boundary. A local buyer uses relational records and JSON Schema; a separately modeled seller exposes RDF with SHACL validation. A manually authored adapter and a version-pinned SKOS exact mapping independently transform the two representations into an agreed minimal reservation contract. Exact terms and mapping version are bound to signed authority and merchant acceptance. No universal private enterprise ontology is required.

## Example 1: different syntax, same reservation

A buyer expresses the start time in a numeric timezone offset and the fee in Canadian cents. The seller expresses the same instant in UTC and the fee as a decimal Canadian dollar amount. The accepted agreement normalizes exactly into the same resource, interval, price and action. Authority and merchant commitment are verified before the resource owner's booking write. A tentative hold, unrecognized vocabulary, absent timezone, incorrect amount or pickup action is not silently equated with a confirmed reservation.

## Example 2: agreement is not physical fulfillment

The actual PostgreSQL scheduler enforces exclusivity across distinct transaction identifiers. Each profile handled 3 concurrent pairs, each with one winning reservation and one overlap rejection. Resource-owner readback independently binds the exact booking and commitment; lack of observation, bad signature or a signed claim of pickup is not evidence of collection. Verified pickups: 0.

## Measured comparison

Both the competent direct standards adapter and pinned declarative profile handled 66 matched cases correctly each. Each held 33 meaning mismatches before execution, recorded 24 nonseed booking effects (including race winners), and allowed 0 unauthorized effects. 12 approved reservation confirmations, 18 blocked dispositions and 36 holds per adapter. Equivalent outcomes do not prove the generic profile improves correctness, or that arbitrary semantic mappings can be inferred.

## Where this leaves the motive

The test establishes a bounded local capability: two different internal representations interoperated through shared, explicitly agreed meaning. It does not establish industry-wide ontology independence, independently administered firms, arbitrary service semantics or a novel foundational protocol. The next differentiating test compares independently implemented and operated mappings, profile changes, integration effort, independently sourced delivery evidence and full business-process composition with existing standards. Reuse what already works.

[Case study](../case-studies/EXP-043-v1/index.md) · [Runnable tests](../research-design/EXP-043-v1/README.md) · [Raw metrics](../experiments/EXP-043-v1/metrics.json)
