# Outcome Commons: the website-to-outcome research agenda

**Status:** research direction, not a specification or a claim of invention. Updated 2026-12-30.

## Executive intention

Imagine visiting a business website and seeing a recognizable **Connect an agent** button. The owner has opted in. A person can connect a preferred assistant, or use ordinary software. The client discovers what services the business actually offers, learns exactly what it can do, obtains the user's authorized commitment, completes the permitted transaction, and returns a traceable record of what happened.

The visible button is the human-friendly entry point. The technical counterpart is machine-readable discovery and a provider-neutral protocol. A business does not have to adopt a particular AI model, cloud platform, payment processor, or central intermediary. A deterministic program must be able to implement the same protocol without a language model.

The long-term ambition is a widely adoptable protocol and reference implementation for service transactions on the web. The project may offer an implementation, certification/conformance tools or supporting infrastructure later, but it has not established novelty, standards adoption, or exclusive rights. The research will first establish whether a differentiated primitive is needed.

## Important prior art: avoid reinventing the web

See the [research director decision record](RESEARCH_DECISIONS.md) for the expanded stack comparison (MCP, UCP order and idempotency, ACP, AP2, x402, MPP, identity, provenance and durable recovery) and measurable foundational-technology tests.

| Existing technology | Documented capability | Research treatment |
|---|---|---|
| [WebMCP](https://developer.chrome.com/docs/modern-web-guidance/guides/webmcp/webmcp) | Website exposes structured browser tools for discovery and execution. | Prefer as an optional browser adapter. A button alone is not new. |
| [Universal Commerce Protocol (UCP)](https://ucp.dev/latest/specification/overview/) | Business profiles, discovery, negotiation, services and transport bindings. | Compare formal business profile, checkout and order semantics before proposing a new discovery format. |
| [Agentic Commerce Protocol (ACP)](https://www.agenticcommerce.dev/docs) | Programmatic purchase between agent, buyer, merchant and payment provider. | Reuse compatible checkout semantics; do not duplicate an existing purchase flow. |
| [Agent Payments Protocol (AP2)](https://ap2-protocol.org/ap2/specification/) | Mandates establish constrained payment authority and evidence of what participants authorized. | Do not invent a new payment network. Investigate post-commitment fulfillment evidence beyond payments. |
| [RFC 8615](https://www.rfc-editor.org/rfc/rfc8615.html) | Registered well-known URIs for service metadata discovery. | Use established web discovery mechanisms; avoid claiming an unregistered path is a universal standard. |
| [RFC 9421](https://www.rfc-editor.org/rfc/rfc9421.html) | Authentication and integrity for selected HTTP message components. | Reuse standard signing and content-binding mechanisms. Signatures authenticate assertions, not physical truth. |
| [W3C PROV](https://www.w3.org/TR/prov-dm/) | Origin, derivation and responsibility of information. | Compare provenance representation and common dependencies. |
| [in-toto](https://in-toto.io/docs/specs/) | Software supply-chain attestations and verifiable evidence chains. | Baseline for software artifacts, rather than pretending evidence chains are new. |
| [IETF agentic overlay draft](https://datatracker.ietf.org/doc/draft-xu-agentic-overlay-network-architecture/) | Proposed cross-domain agent infrastructure. | Treat draft as prior art, not accepted Internet standard. |

**Candidate gap, not yet established:** independently justified post-commitment outcome evidence that binds a specific accepted service promise to a traceable lifecycle across independent providers and domains, including missing, dependent, disputed, partial or misleading reports. Existing standards may permit this through extensions. If so, prefer a standards-compatible profile or adapter instead of inventing a redundant protocol.

## Proposed architecture for experiments

1. **Discovery:** business publishes a versioned, same-origin, machine-readable service description and a user-facing entry point. Discovery is read-only, cacheable, and cannot authorize an action. Test compatible UCP and WebMCP adapters before defining any new public link relation or discovery URI.
2. **Authorization:** user delegates limited authority for a named service, identity, terms, expiry and exact allowed side effects. Discovery is not consent. Real money and irreversible transactions remain outside research tests.
3. **Commitment:** distinct parties accept canonical exact service terms, including price or resource limit, deadlines, revision and completion criteria. Separate accepted terms from client-written summaries.
4. **Execution:** provider implements an authenticated, idempotent state machine. Retries cannot silently produce duplicate work or payments. Revocation, cancellation, expiry and incomplete work have explicit states.
5. **Evidence:** provider and independent verifier produce scoped, attributable records that bind to the commitment. A receipt may establish a promise or claimed execution without establishing fulfillment. Conflicting or missing evidence yields review/defer.
6. **Accountability:** audit trail identifies the commitment, events, evidence origins and disputed facts. It does not determine legal liability without an agreed legal framework.

The protocol engine is deterministic. AI may suggest an intent, choose among offered capabilities, or critique evidence but cannot override authorization, cryptographic checks, transaction state, or the verification policy.

## Next experiment sequence (planned, not results)

**A — Discovery and exact commitments.** Two mock business websites, two independent service categories, a regular script client and an Ollama-assisted client. Freeze common wire representation and compare the same authorized intents, including stale offers, changed terms, absent authorization and duplicate requests. Measure discovery and transaction message counts; check both clients achieve identical semantics for identical wire input. No real transactions.

**B — Evidence lifecycle.** Extend the commitment benchmark to delayed, duplicated, conflicting and missing evidence, model-independent replay and idempotency. Test independent observations versus shared upstream evidence. Compare receipt-only approval, standards-compatible evidence and conservative review. Test a digital-build outcome alongside a shipping/service outcome.

**C — Cross-implementation interoperability.** Have an implementation written in a second language consume messages from the first using only the documented contract. Evaluate schema version negotiation, invalid inputs and independently verified result/receipt checks.

**D — Scaling under stress.** Fix correctness targets and increase independent merchants, clients, concurrent transactions, evidence records and retries. Record throughput, p50/p95/p99 latency, CPU, memory, bytes per transaction, storage growth, cache hit rate and failure recovery. Report compute environment, exact workloads, run repetitions and variability. Test backpressure, state recovery, partitioning and resource limits. Test that the design does not require every transaction to traverse a global central AI service. Do not extrapolate from one laptop to Internet scale.

Every experiment starts with a frozen plan, actual evidence and an appropriate baseline; publish measured results, negative cases, uncertainty, and limitations according to [PAPER_SPEC.md](PAPER_SPEC.md) and [TECHNICAL_AUTHOR.md](TECHNICAL_AUTHOR.md). Existing EXP-001–030 remain useful foundational evidence about compatibility, commitments, correlation and failure boundaries, not proof of this broader protocol.

## Research gates

- Opt-in service discovery and explicit authorization, based on existing standards wherever possible.
- Independent deterministic clients and AI-assisted clients interoperating with distinct services.
- Traceable commitment, execution, and verified outcome under scoped assumptions; safe refusal when evidence is insufficient.
- Reproducible workload scaling with explicitly measured correctness, latency, throughput and resource consumption.
- Prior-art comparison showing whether a useful gap remains or a new profile/implementation is sufficient.
- Open, auditable specification and independent replication before any claims of adoption or novelty.

**The website button is the doorway. The research is the interoperable transaction lifecycle and its evidence behind it.**