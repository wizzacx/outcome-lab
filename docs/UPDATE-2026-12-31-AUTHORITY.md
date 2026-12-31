# A valid signature is not current permission

**December 31, 2026 | EXP-047**

## What was executed

Actual Ory Hydra OAuth authority issued synthetic machine-client JWTs. Two executions of the same eight-case frozen design yielded 16 paired observations. Offline signed-token checks accepted 6; live introspection plus exact resource policy accepted 2, refused 12 and held 2. This is an authorization probe with no requested business effects.

## Example 1 · Revoked, yet still signed

A usable access token is revoked on the actual issuer. Although the unexpired JWT still passes offline signature validation, live token introspection on that same redacted token digest returns inactive. Existing OAuth supports this narrow primitive; we do not need to invent a new revocation protocol.

## Example 2 · Active is not enough

The actual issuer reports wrong-scope and wrong-audience tokens as active. Exact resource-side scope and recipient checks refuse them. When the issuer process is stopped, live verification holds the fresh request because permission is unknown; offline validation still accepts its signed bytes.

## What this does not prove

No actual end-user delegation or RAR integration, independent authority owner, durable effect, external fulfillment, or real transaction took place. The next acceptance test must integrate existing live authorization with the signed merchant/receiver boundary and revoke before durable execution, including interruption and lock races. Static token checking is complementary integrity evidence, not proof of current permission.

[Case study and references](../case-studies/EXP-047-v1/index.md) · [Runnable source](../research-design/EXP-047-v1/README.md) · [Study acceptance gates](../STUDY_SCOPE.md)
