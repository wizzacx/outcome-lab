<div align="center">

# Outcome Commons

### One button. Any agent. A traceable outcome.

**Research led by Mayank Badole** · Open-source software, Apache 2.0

[Research dashboard](https://wizzacx.github.io/outcome-lab/) · [Acceptance gates](STUDY_SCOPE.md) · [Archive](archive/README.md)

[![Research validation](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml/badge.svg)](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml)

</div>

> **Verdict: the foundational gap is not yet established.** Existing standards matched our strongest tested baselines. This project explores whether a provider-neutral, governed transaction boundary can reduce business integration friction and enable independently accountable outcomes. It is not a production network, approved standard, or proof of novelty.

## The idea

A participating business puts a discoverable **Connect an agent** control on its website. Any compatible AI or ordinary software can find its services, agree exact terms, act with scoped permission, and return evidence tied to the accepted commitment.

```mermaid
flowchart LR
    A[Discover] --> B[Authorize]
    B --> C[Commit]
    C --> D[Execute and recover]
    D --> E[Verify]
    E --> F[Audit]
```

[Try the illustrative transaction](https://wizzacx.github.io/outcome-lab/concept.html) · [Replay actual local evidence](https://wizzacx.github.io/outcome-lab/EXP-046-v1.html#agency-replay)

## Evidence that matters now

| Question | Current evidence | Boundary |
| --- | --- | --- |
| Can agents discover and use the same business? | [EXP-036](case-studies/EXP-036-v1/index.md), [EXP-037](case-studies/EXP-037-v1/index.md) | Local website and actual SDKs; deterministic scope guards independent of model mistakes. |
| Can a grant bypass the merchant? | [EXP-038](case-studies/EXP-038-v1/index.md), [EXP-042](case-studies/EXP-042-v1/index.md) | Local signed exact commitment and durable effect, not an independently operated firm. |
| Is existing verification sufficient? | [EXP-039](case-studies/EXP-039-v1/index.md) | Full in-toto verifier suffices for two bounded digital predicates; no new verifier established. |
| Can different local meanings interoperate? | [EXP-043](case-studies/EXP-043-v1/index.md), [EXP-044](case-studies/EXP-044-v1/index.md), [EXP-045](case-studies/EXP-045-v1/index.md) | Independent local implementations; no demonstrated integration advantage over existing tools. |
| Can authority change and execution recover? | [EXP-046](case-studies/EXP-046-v1/index.md), [EXP-047](case-studies/EXP-047-v1/index.md) | TUF policy, local crash recovery and actual OAuth revocation/introspection; live effect integration and external trust remain open. |

Historic and superseded results remain immutable and accessible in the [archive](archive/README.md). Every active and archived experiment has a recorded classification, and every open claim has a falsifiable acceptance test in the [study-wide map](STUDY_SCOPE.md).

## What must still happen

1. Integrate actual live OAuth introspection/revocation with the signed durable business effect, including races and authority outage.
2. Consenting independent business operators, with their own domains, systems, keys, and evidence.
3. Real cross-service interruption/recovery with durable outbox/inbox and uncertain state handling.
4. Independent fulfillment evidence across different service types and lawful settlement.
5. Measured human integration effort and scaling, compared with capable existing standards.

**No progress percentage.** Gates close when evidence establishes them, not when more experiments exist. [Full prioritized dashboard](https://wizzacx.github.io/outcome-lab/).

## Reproduce or review

- [Latest experiment and runnable commands](research-design/EXP-047-v1/README.md)
- [Independent operator trial kit](research-design/EXP-044-v1/OPERATOR-TRIAL.md)
- [Architecture and trust boundaries](ARCHITECTURE.md)
- [Research and artifact standard](PAPER_SPEC.md)
- [Free design workflow and agent](docs/DESIGN_AGENT.md)
- [Historical research index and archive](RESEARCH_INDEX.md)

The research artifacts and case-study references remain public. Software is Apache 2.0; see [copyright and licensing](COPYRIGHT.md).
