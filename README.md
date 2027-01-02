<div align="center">

# Outcome Commons

### One button. Any agent. A traceable outcome.

**Research led by Mayank Badole** · Open-source software, Apache 2.0

[Research dashboard](https://wizzacx.github.io/outcome-lab/) · [Interactive status experiment](https://wizzacx.github.io/outcome-lab/update-token-status-2027-01-01.html) · [Research paper](docs/paper/outcome-commons-manuscript.md) · [Acceptance gates](STUDY_SCOPE.md) · [Archive](archive/README.md)

[![Research validation](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml/badge.svg)](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml)

</div>

> **Verdict: the foundational gap is not yet established.** Existing standards matched our strongest tested baselines. This project explores whether a provider-neutral, governed transaction boundary can reduce business integration friction and enable independently accountable outcomes. It is not a production network, approved standard, or proof of novelty.

## The idea

A participating business puts a discoverable **Connect an agent** control on its website. Any compatible AI or ordinary software can find its services, agree exact terms, act with scoped permission, and return evidence tied to the accepted commitment.

![Scientific architecture diagram showing discovery, agreement, cached credential status, separate transaction authority and commitment, durable effect, and independent outcome evidence.](docs/figures/transaction-boundaries.svg)

*Figure 1. Proposed transaction and evidence boundaries. The components have been exercised in bounded local tests; independent business deployment, external truth, and integration-effort benefit remain open.*

[Try the illustrative transaction](https://wizzacx.github.io/outcome-lab/concept.html) · [Experience the cached-status replay](https://wizzacx.github.io/outcome-lab/update-token-status-2027-01-01.html) · [Replay actual local evidence](https://wizzacx.github.io/outcome-lab/EXP-046-v1.html#agency-replay)

## Scientific paper

**Outcome Commons: an empirical study of governed agent-to-business transactions.** Repository research manuscript, not a peer-reviewed or venue-accepted publication. Methods, comparative results, artifact references, limitations and the next falsifiable independent-business trial are in the paper.

[Read the manuscript](docs/paper/outcome-commons-manuscript.md) · [Download PDF](docs/paper/outcome-commons-manuscript.pdf) · [Artifact and reporting specification](PAPER_SPEC.md)

## Evidence that matters now

| Question | Current evidence | Boundary |
| --- | --- | --- |
| Can agents discover and use the same business? | [EXP-036](case-studies/EXP-036-v1/index.md), [EXP-037](case-studies/EXP-037-v1/index.md) | Local website and actual SDKs; deterministic scope guards independent of model mistakes. |
| Can a grant bypass the merchant? | [EXP-038](case-studies/EXP-038-v1/index.md), [EXP-042](case-studies/EXP-042-v1/index.md) | Local signed exact commitment and durable effect, not an independently operated firm. |
| Is existing verification sufficient? | [EXP-039](case-studies/EXP-039-v1/index.md) | Full in-toto verifier suffices for two bounded digital predicates; no new verifier established. |
| Can different local meanings interoperate? | [EXP-043](case-studies/EXP-043-v1/index.md), [EXP-044](case-studies/EXP-044-v1/index.md), [EXP-045](case-studies/EXP-045-v1/index.md) | Independent local implementations; [catalog/revision comparison](research-design/held-out-vocab/README.md) matched 48/48 in each mapping arm. Human advantage unmeasured. |
| Can authority change and execution recover? | [EXP-046](case-studies/EXP-046-v1/index.md), [EXP-047](case-studies/EXP-047-v1/index.md) | TUF policy, actual OAuth revocation at effect boundary and durable workflow recovery. Independently governed cutoff and external trust remain open. |
| Can routine credential status checks be private and efficient? | [Token Status List probe](research-design/token-status-list/README.md) | Signed issuance-relative cache: 2 vs 128 HTTP requests for 128 valid checks; stale revocation decisions remain possible. Live scoped authority, merchant commitment and resource ordering remain separate. |

Historic and superseded results remain immutable and accessible in the [archive](archive/README.md). Every active and archived experiment has a recorded classification, and every open claim has a falsifiable acceptance test in the [study-wide map](STUDY_SCOPE.md).

## What must still happen

1. Consenting independent business operators, with their own domains, systems, keys, and external evidence.
2. Measure actual mapping and revision effort with counterbalanced role-specific tasks and capable existing standards.
3. Test privacy/minimum disclosure, authenticated cross-service interruption, and independently governed cutoff.
4. Independent fulfillment evidence across different service types and lawful settlement.
5. Measure sustained scale and governance under realistic workloads.

**No progress percentage.** Gates close when evidence establishes them, not when more experiments exist. [Full prioritized dashboard](https://wizzacx.github.io/outcome-lab/).

## Reproduce or review

- [EPCIS custody fixture and reproducible SHACL loader defect](research-design/epcis-custody/README.md)
- [Credential-status comparison and replay evidence](research-design/token-status-list/README.md)
- [Local minimum disclosure comparison](research-design/selective-evidence/README.md)
- [Catalog/revision comparison and runnable evidence](research-design/held-out-vocab/README.md)
- [Independent operator handoff smoke kit](research-design/operator-handoff/QUICKSTART.md)
- [Held-out operator task design](research-design/held-out-vocab/operator-study/README.md)
- [Architecture and trust boundaries](ARCHITECTURE.md)
- [Research and artifact standard](PAPER_SPEC.md)
- [Free design workflow and agent](docs/DESIGN_AGENT.md)
- [Historical research index and archive](RESEARCH_INDEX.md)

The research artifacts and case-study references remain public. Software is Apache 2.0; see [copyright and licensing](COPYRIGHT.md).
