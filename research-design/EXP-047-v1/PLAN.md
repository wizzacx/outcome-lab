# EXP-047 draft: actual OAuth authority check

Question: does a resource-side live check with existing OAuth2 introspection and
revocation provide behavior unavailable to offline JWT signature, audience,
issuer, expiry and scope validation alone? Hypothesis: offline correctly checks
signed grant constraints, but cannot immediately know revocation or issuer outage.

Frozen case criteria: valid usable token allow/allow; unknown token deny/deny;
tampered token deny/deny; signed wrong scope deny/deny; signed wrong audience
deny/deny; revoked unexpired token allow/deny; expired token deny/deny;
fresh usable token while authorization server stopped allow/hold.
Live resource policy requires active=true and exact client, audience, issuer,
scope and access-token use. A failed transport is unknown/hold, not approval.
The static comparator verifies real RS256 using issuer public JWK cached before
revocation; no fabricated JWT verifier. Each decision is computed from the actual
response or token, not from the answer key; planned expectations are only for
scoring the test runner's observations. The one-admin loopback uses official Hydra
v2.3.0 with disposable in-memory DB and synthetic client_credentials; no end-user,
consent, externally administered authority, RAR, real effects or production claims.

Samples are fixed adversarial cases, not performance or population results.
Use raw sanitized responses with secret/token replacements at issuance. Public
JWKs are valid artifacts but no private keys are saved. Revocation may have a
gap between check and effect; no atomic effect bound or network trust is proved.

References: [Hydra v2.3.0](https://github.com/ory/hydra/releases/tag/v2.3.0);
[Hydra introspection](https://www.ory.com/docs/hydra/guides/oauth2-token-introspection);
[RFC 7662](https://www.rfc-editor.org/rfc/rfc7662);
[RFC 7009](https://www.rfc-editor.org/rfc/rfc7009).
