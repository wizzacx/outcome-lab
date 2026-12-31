# Research director — decision record 2026-12-30

**Status:** proposed research direction; not a finding or a product launch. The public button is the entry point, but a wrapper that only exposes a merchant API and collects payment is not by itself evidence of a foundational gap.

## Reuse the existing stack first

| Layer | Existing primary source | What the research should do |
|---|---|---|
| Capability discovery and tool calls | [MCP tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [WebMCP](https://developer.chrome.com/docs/modern-web-guidance/guides/webmcp/webmcp) | Adapt typed tools; direct non-AI clients remain supported. MCP itself notes lost tool responses can invite repeated effects. |
| Merchant commerce | [UCP order overview](https://ucp.dev/specification/order/), [order REST](https://ucp.dev/specification/order-rest/), [signatures and idempotency](https://ucp.dev/specification/signatures/), [ACP](https://www.agenticcommerce.dev/docs) | Reuse discovery, checkout, orders, signed asynchronous updates, reconciliation and request deduplication where supported. Do not call those gaps. The [draft UCP order spec](https://ucp.dev/draft/specification/shopping/order/) also specifies stable webhook identifiers and timestamps for retries. |
| Delegation and identity | [AP2 agent authorization](https://ap2-protocol.org/ap2/agent_authorization/), [Visa Trusted Agent Protocol](https://developer.visa.com/docs/trusted-agent-protocol/trusted-agent-protocol-specifications) | Use authorization constraints and identity signals rather than inventing an agent identity network. A signature alone is not proof of fulfillment. |
| Settlement | [x402](https://docs.x402.org/introduction), [Machine Payments Protocol](https://github.com/tempoxyz/mpp-specs/blob/main/README.md) | Compare pay-per-request HTTP challenge flows and receipt binding; optional adapters, no actual payments. A payment receipt is not necessarily proof that a promised service was delivered. |
| Recovery | [HTTP Idempotency-Key Internet-Draft, revision 09](https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-idempotency-key-header-09), [transactional outbox pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) | Use durable deduplication, atomic local operations, retry reconciliation, and idempotent consumers. A local key does not magically atomically cover a remote side effect. |
| Evidence | [W3C PROV constraints](https://www.w3.org/TR/prov-constraints/), [in-toto specifications](https://in-toto.io/docs/specs/) | Model provenance and attestation; investigate cross-domain outcome verification and conflicting dependent evidence. |

Primary sources consulted on 2026-12-30. This matrix is an initial comparison, not exhaustive conformance analysis. Protocol drafts and implementations may change.

## Foundational-technology tests

The research director will prioritize measurable integration friction and durable problems, rather than AI hype. Four questions determine whether to promote or stop a direction:

1. **Composability:** Can different tools and business systems interoperate against the same minimal, versioned contract? Count adapters, integration steps, handwritten glue, and rejected/mismatched requests. Compare against a competent existing stack, not a deliberately poor implementation.
2. **Bottleneck removal:** Define the bottleneck before scoring: total integration time, amount of custom code, transaction messages, end-to-end latency, safety/correctness under faults, or repeatability. A tenfold improvement is an ambitious hypothesis, not a requirement to fabricate or a current claim. Record negative results and trade-offs.
3. **Ecosystem evidence:** Monitor public primary specifications, open-source issues/release changes, real interoperability artifacts and cloud/vendor SDKs; distinguish activity, stars and marketing from working integrations or adoption. Avoid unsupported claims of demand and avoid contacting external people without permission.
4. **Longevity:** Ask whether the issue (distributed transactional semantics, consent, heterogeneous service descriptions, independent fulfillment evidence and recovery) persists with deterministic software and different model generations. If existing compatible standards suffice, build a profile/reference implementation instead of a redundant protocol.

## Next research decision

The first cross-domain commitment evidence benchmark (EXP-031) did not test state transitions or persistence. Next, compare a competent local durable-request baseline with a candidate that extends idempotent execution to a second durable mock service, binds results to the commitment and defers when conflicting or unconfirmed evidence remains. Simulate failure after the downstream effect but before its response is persisted, restart and retry; count the actual downstream effects separately from acknowledgments. Also test conflicting payload reuse, expiry and revocation, late/out-of-order and conflicting reports, replay across transactions and two domains. No claim of exactly-once remote effects without verified sink guarantees. Freeze final plans, fixtures, baselines and gate before scoring. Later map the mock lifecycle to verified UCP/AP2 and MCP adapters; measure concurrency, bytes, latency, storage and resource usage on stated hardware.

A bounded local Ollama advisory prompt on 2026-12-30 suggested testing stale in-memory idempotency keys after a crash and counting resulting effects. This is a useful hypothesis, not an experimental result. The practical extension is an independent downstream sink with persistent effect counts and an intentional lost-response failure window.

## Product and research are separate

The product candidate is an embeddable merchant entry point with adapters to existing standards, explicit consent, service execution, and an inspectable evidence trail. The research question is whether the evidence and recovery layer or an interoperability profile removes meaningful integration friction that the established stack does not already solve. The public lab must show a clearly labeled sandbox transaction, including both a successful case and uncertainty/failure, with no real charge, no AI requirement, and no suggestion that a universal production integration is already deployed.


## Decision update — EXP-032 (2026-12-30)

The frozen recovery benchmark separates expected decision disposition from actual committed effects. This matters because a completion observation can be accurate about existence while omitting repeated work. See the [versioned case study](case-studies/EXP-032-v1/index.md) and the [frozen protocol](research-design/EXP-032-v1/PLAN.md). The new experiment uses actual local subprocess exits and two durable mock ledgers, not networked independent businesses. It does not demonstrate novel deduplication: Lee et al., [Implementing Linearizability at Large Scale and Low Latency (SOSP 2015)](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf), already describe durable execution records and retry identity. UCP and MCP provide relevant existing contracts. A differentiated contribution would need to be an interoperable commitment/evidence profile, a way to reduce integration friction, or another rigorously demonstrated gap.

Next falsifiable step: implement a narrow transport and discovery contract connecting independent software clients and mock service processes, with explicit version and capability negotiation and independently checked evidence. Compare against existing tools and measure implementation effort and correctness. Only after this works, increase concurrent merchants and measure message sizes, latency percentiles, throughput, persistence growth and resource costs. Keep receiver capability and evidence provenance explicit rather than treating a retry key or paid receipt as sufficient.

## Living architecture and evidence ledger

The [architecture map](ARCHITECTURE.md) is now the executive view. A study count is not a maturity score. Every experiment must map to a reviewed finding, design decision and scope boundary in `architecture.json`; component states and acceptance gates change only when new evidence warrants it. The release workflow rejects an unmapped or multiply assigned experiment and renders the technical and public maps from the same source. The next gate is end-to-end transport between separate synthetic business services and independent implementations, followed by concurrency and comparison with capable standards. Until then, the architecture remains component validation, not deployed infrastructure.

## External evidence audit — 2026-12-30

The [source and claim ledger](knowledge/README.md) records ten primary documents and code/schema/documentation reviews (seven pinned file digests), rather than treating citation lists as experiments. Xing et al.'s 2001 architecture and Telang and Singh's commitment-based formal model directly challenge broad novelty; the existing UCP reference negotiates forms and validates REST/MCP payloads, ACP specifies idempotency collisions and signed order events, in-toto binds typed predicates to subjects, and Kudu/RIFL already specify durable retry patterns. The UCP Flower Shop sample is transitional; the larger Sample Store described in that repository is forthcoming at the inspected revision. No external software was executed in this audit. Next: compare an actual relevant UCP reference or a documented spec subset, existing commitment semantics and existing attestation representation before extending our profile. Narrow or abandon the novelty hypothesis if the existing composition suffices. The prior mock baselines are not evidence of improvement over these systems. The ledger checks local numerical claims but cannot automatically judge external literature interpretation.
