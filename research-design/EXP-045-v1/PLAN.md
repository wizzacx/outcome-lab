# EXP-045: standards-aligned ingress correction and symmetric faults

EXP-044 found that both independently authored direct and profile peers refuse integral
decimal/exponent spellings. The existing jq comparator accepts them, but a typical
IEEE-754 conversion can silently round a nonintegral amount into an integer. Test
whether exact representation normalization, not a new mapping language, resolves this.

Two independently authored standalone Python and Node ingress implementations accept
only a bounded JSON object with duplicate decoded member names forbidden, exact integral
numbers within ±(2^53−1), explicit size/depth/exponent bounds, and no malformed UTF-8
or unpaired surrogates. Booleans remain booleans and are refused as monetary amounts
by the existing adapters. Normalize exact integer decimal/exponent notation, reject
mathematically fractional/unsafe values before float conversion. No general JSON
canonicalization claim; JCS remains the contract encoding rule. Apply identical
normalized input to existing direct/profile and jq paths, without modifying the frozen
EXP-044 adapters. Compare raw and corrected ingress paths, not a weak completion check.

Four version pairs × two fault sides × the frozen scenario set, with exact expected
semantic agreement only for equal, integral decimal and integral exponent spellings.
Each mutation targets the Python side and independently the Node side: no one-sided
conformance claim. No authority/commitment or resource writes in this bounded ingress
study. EXP-044 already tests signed reservation bindings and restart. The new gate is
zero incorrect agreements or false holds after correction on all arms. Preserve raw
negative results, including jq float precision loss if observed. No independent firms
or general ontology semantics established. Existing exact numeric parsing and JSON
Schema semantics are adopted; these are not a new protocol.
