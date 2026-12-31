# A signed mapping update is not a business authorization

**December 31, 2026 | EXP-046**

## Research result: adopt established update security

Actual Python TUF reference clients, direct and bridge, correctly handled 14 cases each, delivering 2 valid target updates and holding 12 faulty updates. Both reject rollback, tampered targets, insufficient signatures, expiry, mixed metadata and absent targets. The bridge has no demonstrated cryptographic advantage. TUF already supplies secure distribution; application policy still decides which effects may execute.

## Example 1: valid signature, wrong business version

Two approved mapping-version signers authorize published metadata. The client verifies signatures, version, expiry and hashes. A newer valid TUF metadata version deliberately contains an older application policy. The resource refuses the older policy epoch even though its distribution is authentic. Pending effects using a retired or revoked mapping do not execute, but an already booked contract is not silently rewritten or cancelled.

## Example 2: interrupted response and explicit cancellation

An actual resource-owner child writes its reservation to PostgreSQL and exits with code 79 before acknowledging. The exact retry recovers the recorded booking; prior rows retain their original contract and map digest. Revocation is not cancellation: only a separately signed, scoped cancellation frees the slot. 2 missing/forged cancellation grants blocked; 1 durable cancellation, 2 active rows, 3 total rows including an authorized rebooking. 3 signed resource observations; no verified physical pickup.

## What the stress regression found

Checking grant expiration only before acquiring the database lock allowed an expired cancellation to change a booking. The actual post-score regression confirmed a waiting advisory lock and released it after expiry. In both before/after trials the old code cancelled after expiry; the corrected code checked again under the lock and refused. The original negative evidence and frozen case are preserved.

## What remains open

TUF profile publication is not an OAuth authorization server, real access-token revocation, legal settlement, or independent physical proof. The two signers, merchant and resource roles were all locally administered. The next test needs actual live token introspection/revocation, durable cross-service outbox/inbox under interruption, and independently administered operators. A new foundational gap remains unestablished.

[Formal case](../case-studies/EXP-046-v1/index.md) · [Reproduction and raw evidence](../research-design/EXP-046-v1/README.md) · [Study scope](../STUDY_SCOPE.md)
