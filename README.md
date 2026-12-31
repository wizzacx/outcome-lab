<div align="center">

# Outcome Commons

### One button. Any agent. A traceable outcome.

Researching a provider-neutral way for software to discover what businesses offer,<br>act with permission, and verify that an agreed service was actually delivered.

[**Explore the lab**](https://wizzacx.github.io/outcome-lab/) · [Architecture](https://wizzacx.github.io/outcome-lab/architecture.html) · [Sources & claims](https://wizzacx.github.io/outcome-lab/knowledge.html) · [Executive guide](docs/EXECUTIVE_OVERVIEW.md)

[![Research validation](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml/badge.svg)](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml)

</div>

> **Research status: component validation.** The lab contains real, bounded synthetic experiments and a browser illustration. It is not a deployed commerce network, certified protocol, independent replication, or proof of novelty.

## The problem

What if every participating business website could offer one recognizable **Connect an agent** button? A user could let their chosen assistant—or a regular program—discover services, accept exact terms, perform an authorized action and return a record of what happened.

A confirmation message does not prove a promised service was delivered. A payment receipt does not prove that the right work was done. A retry after a lost response can even cause extra work. We are investigating whether existing standards can be composed to solve these problems across service categories, and what remains missing.

```mermaid
flowchart LR
    U["User"] --> C["Any compatible client"]
    C -->|Discover, authorize, commit| M["Business"]
    M -->|Execute & recover| S["Service receiver"]
    S -->|Evidence| V["Verifier"]
    O["Independent observer"] --> V
    V -->|Met / not met / unknown| U
```

*Proposed architecture, not a running network. No central AI service is required.*

## See what the research actually established

| Measured result | What it tells us | Evidence |
| --- | --- | --- |
| 13/13 vs 4/13 | Commitment-bound verification outperformed receipt-only classification in each matched synthetic domain and repeat. | [EXP-031](case-studies/EXP-031-v1/index.md) |
| 10 vs 14 actual mock effects | Local receiver-bound recovery avoided four extra effects per domain and repeat when responses were lost. | [EXP-032](case-studies/EXP-032-v1/index.md) |
| 0.008% → 3.2% | Shared evidence can defeat apparent agreement under a specified model, not an observed real-world error rate. | [EXP-010](case-studies/EXP-010/index.md) |

These results concern constructed cases, not capable industry baselines or production systems. They do not establish that we invented commitments, recovery or evidence-based verification. [See precisely what's missing and the next acceptance tests.](ARCHITECTURE.md)

## Try it and check the evidence

No AI account, paid API, deployment or package install is required for these local checks. Requires Git, Python 3 and Node.js. The website demo runs in the browser.

```sh
git clone https://github.com/wizzacx/outcome-lab.git
cd outcome-lab

# Check the existing public record.
python3 tools/author.py --check
python3 tools/architecture.py --check
python3 tools/knowledge.py --check

# Run software and teaching-model checks.
python3 -m unittest discover -s tests -v
node demo-test.cjs
node landing-test.cjs

# Recompute the metrics for a released experiment from its records.
python3 tools/author.py --calculate experiments/EXP-032-v1
```

These commands verify internal consistency, hashes, matched cases and documented numeric assertions. They do not prove external literature interpretations or independently recreate the original experiments. Each versioned case includes its frozen source, fixtures, method and run command; follow the case-specific instructions to reproduce the experiment.

[Try the interactive transaction](https://wizzacx.github.io/outcome-lab/#transaction-demo) · [Explore the witness model](https://wizzacx.github.io/outcome-lab/lab.html)

## What informs the design?

The [source and claim ledger](knowledge/README.md) records primary papers, concrete upstream repositories, pinned source versions, exact passages, what we inspected, and how each changes our technical direction. It distinguishes external claims, internally measured results and unproved hypotheses.

- [Xing et al. (2001)](https://www.csc2.ncsu.edu/faculty/mpsingh/papers/databases/ieice-xing-wan-rustogi-singh-01.pdf): decentralized business commitments and exceptions are established research, not our invention.
- [UCP reference implementation](https://github.com/Universal-Commerce-Protocol/ucp/tree/main/reference) and [ACP](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol): discovery, checkout, negotiation, order events and idempotency already have concrete specifications.
- [in-toto attestation](https://github.com/in-toto/attestation) and [RIFL](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf): compare existing evidence formats and recovery mechanisms instead of reinventing them.

The candidate gap is **independently assessed fulfillment tied to an exact accepted promise across services under failure**. Existing work may already solve it; the project must demonstrate otherwise or pursue a compatible implementation.

## Repository map

| Location | Purpose |
| --- | --- |
| [docs/](docs/) | Executive explanation and reading guide |
| [knowledge/](knowledge/) | External sources and checked claim ledger |
| [research-design/](research-design/) | Frozen plans, source and fixtures before experiments |
| [experiments/](experiments/) | Immutable versioned evidence bundles, logs and metrics |
| [case-studies/](case-studies/) | Generated technical reports and historical evidence |
| [historical-artifacts/](historical-artifacts/) | Sanitized, replayable original source where cleared |
| [site/](site/) | Public website and generated experiment pages |
| [tools/](tools/) · [tests/](tests/) | Validation, publication and regression checks |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Living component and acceptance-gate map |
| [PAPER_SPEC.md](PAPER_SPEC.md) · [TECHNICAL_AUTHOR.md](TECHNICAL_AUTHOR.md) | Technical writing and reproducibility rules |

## Research and contribution

The next acceptance gate is a documented end-to-end exchange between separate sandbox merchants and independently implemented clients, compared against a competent existing implementation. Then: concurrency, privacy, authenticated independent evidence, and integration friction.

[Full executive guide](docs/EXECUTIVE_OVERVIEW.md) · [Research decisions](RESEARCH_DECISIONS.md) · [Research index](RESEARCH_INDEX.md) · [Contribution guide](CONTRIBUTING.md) · [Security boundaries](SECURITY.md) · [Download research record](research-archive.zip)

A public repository is not automatically open-source licensed. No project license has yet been selected; inspect and reproduce within rights granted by applicable law. Third-party materials retain their respective terms.

<sub>Outcome Commons is a research programme. Outcome Lab is the original experiment environment.</sub>
