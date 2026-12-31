# Independent implementations: does the architecture reduce integration friction?

**December 31, 2026 | EXP-044 and EXP-045**

## Research answer

Not demonstrated. Existing tools can already produce compatible terms. Our differentiating hypothesis should be a reusable, governed transaction boundary and lower business onboarding friction, not a new ontology, transformation engine, or signature scheme. An interoperability architecture can be useful without constituting a new foundational standard.

## What changed and how

Two separately authored Python and Node HTTP business adapters each own their local vocabulary, approved versions, private event storage and keys. The actual PostgreSQL resource owner now pins the exact approved pair and artifact digest at merchant and receiver. Each arm tested 96 matched attempts, including 80 ordinary cases: 4 exact agreements and 76 holds. Each arm recorded 6 durable bookings, 0 unauthorized bookings, and replayed a booking after resource-process restart. Separate local implementations, not independent business organizations.

## Integration friction: measured proxies, not human hours

New version-specific files across both peers: direct: 981 bytes and 26 changed lines; profile: 446 bytes and 32 changed lines; jq: 472 bytes and 8 changed lines. The profile is compact in bytes relative to direct handwritten code, but changes more lines than direct and existing jq. The comparison excludes setup, shared engine and review effort; no evidence of lower human onboarding cost. jq executed as a subprocess, not identical transport, so timing is not a performance claim.

## Example 1: same fee, different spelling

An integer minor-unit amount of 2000, 2000.0 or 2e3 means the same amount. Original direct and profile paths each had 16 false holds in the symmetric test. Existing jq accepted integral equivalents. Exact representation normalization before mapping corrected these holds without selecting a model or changing the business ontology.

## Example 2: rounding is not authorization

A record containing 2000.00000000000000000000001 is not an integer amount. The naive jq input conversion produced 8 false agreements after numeric rounding. This is a fault of our conversion pipeline, not an upstream jq defect. The corrected exact ingress refused fractional precision and duplicate names. All three corrected arms scored 144/144 in the matched symmetric representation matrix. No effect requested in that formal study.

## Why the receiver changed

Do not let ambiguous numbers reach agreement, authority or durable effects. The post-score real resource receiver rejects the precision trap and duplicate member before writes, accepts a signed exact integral decimal, then safely replays canonical retry. Recorded durable rows: 1. The exact check applies only to the new approved integer-valued reservation profile; general JSON values and frozen legacy experiments retain their own rules.

## CI found a prior race defect

The full release replay caught an intermittent reservation disconnect. A separate real PostgreSQL stress regression reproduced 6 deadlock exceptions and 6 disconnects in 160 pre-fix attempts. With transaction-scoped resource advisory locks and bounded rollback retry: 0 disconnects and 120 explicit blocks in 160 attempts; 40 single durable winners, no double effects. This is a bounded correction, not a throughput guarantee.

## Where the study stands

The full historical record stays intact. The study-wide acceptance map distinguishes bounded local evidence from unresolved governance, independently administered businesses, cancellation/revocation, settlement, external observation and sustained load. Real independent operator trials require distinct operators, origins, key custody and evidence. No external firm has participated; a reproducible open operator kit is provided. Measure human onboarding time and maintenance effort against strong existing standards before any novelty claim.

[EXP-044 case](../case-studies/EXP-044-v1/index.md) · [EXP-045 case](../case-studies/EXP-045-v1/index.md) · [Scope and acceptance map](../STUDY_SCOPE.md) · [Independent operator trial](../research-design/EXP-044-v1/OPERATOR-TRIAL.md)
