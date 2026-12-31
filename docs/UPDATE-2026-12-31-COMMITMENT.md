# Research update: from authorized intent to committed execution

**December 31, 2026 | EXP-038 validated locally; preliminary follow-up tests executed**

## What changed

The local service kernel now requires an authority grant and a separate merchant-signed commitment with exact matching transaction and terms. SQLite serializes commitment and effect writes. Acknowledgments are returned only after a durable commit. A recorded effect is not a fulfillment claim. The older public test fixture remains immutable.

## Example 1: permission is not an order

A buyer has valid authority to reserve equipment but the merchant has not accepted. Earlier receiver logic accepted such direct calls. In the full matched grid, 30/42 invalid direct-path requests produced a recorded effect in the old fixture and 0/42 did in the hardened path. The new receiver refuses missing, forged, wrong-scope, expired and over-budget proofs. Booking still does not establish physical pickup.

## Example 2: two agents ask for the same commitment

Two buyers submit different authorized grants for one transaction. The old merchant acknowledged both in 70/204 overlapping pairs; its receiver accepted the losing grant in 204/204. The new merchant chose one durable commitment and refused the other in every pair; the losing receiver grant succeeded in 0/204. The winning receiver path recorded 204 effects. Success responses in the old system do not prove two physical effects.

## How we checked it

Actual local HTTP requests, independently checked signatures, call/return histories and durable state underpin EXP-038. Porcupine retrospectively classified 204 original histories illegal and 204 hardened histories valid under the sequential contract. TLC exhausted 5 safe model states and found both legacy counterexamples. Independently implemented RFC 8785 canonicalizers agreed on 208/208 inputs; old restricted serialization differs on 102. Hypothesis generated 101 local operation sequences with 2726 durable state invariant checks. These are bounded preliminary follow-up observations, not population estimates.

## Why this matters and what is still missing

A universal AI button cannot confer authority by itself. Existing cryptography, atomic storage, history checking and canonicalization address the tested flaws; none is a new protocol invented here. The candidate research gap is interoperable meaning and independently assessed fulfillment across organizations with different service commitments and trust administrators. The official SDK path still needs the hardened kernel; existing in-toto fulfillment is separate. RAR, ODRL, procurement profiles and SCITT need actual fit-gap implementations and independent operation. No claim of a real business transaction or a novel foundational technology yet.

[Case study](../case-studies/EXP-038-v1/index.md) · [Raw metrics](../experiments/EXP-038-v1/metrics.json) · [Runnable follow-up tests and sources](../research-design/EXP-040-v1/README.md)
