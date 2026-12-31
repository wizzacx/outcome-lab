# Previous executive overview (archived editorial snapshot)

This is the earlier homepage-era document preserved for historical context. The current decision ledger and active research are in [README](../README.md) and [study scope](../STUDY_SCOPE.md).

<div align="center">

# Outcome Commons

### One button. Any agent. A traceable outcome.

**Project lead: Mayank Badole** · [Apache 2.0 software](../LICENSE)

Researching a provider-neutral way for software to discover what businesses offer,<br>act with permission, and verify that an agreed service was actually delivered.

[**Explore the lab**](https://wizzacx.github.io/outcome-lab/) · [Architecture](https://wizzacx.github.io/outcome-lab/architecture.html) · [Sources & claims](https://wizzacx.github.io/outcome-lab/knowledge.html) · [Executive guide](../docs/EXECUTIVE_OVERVIEW.md)

[![Research validation](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml/badge.svg)](https://github.com/wizzacx/outcome-lab/actions/workflows/research-author.yml)

</div>

> **Research status: working loopback prototype.** Reusable local merchant and receiver services support UCP capability negotiation, signed scoped commitments and official A2A/MCP SDK exchanges. A separate experiment demonstrates two Ollama-backed agency roles. A real local merchant website button and two separately implemented official SDK clients exercise the same invoice service; later tests integrate the hardened kernel, full in-toto verifier, real PostgreSQL reservation, and independent local mappings. The two local model roles now also drive that SDK path; their over-budget mistakes show why independent authorization is necessary. This is not a deployed commerce network, certified protocol, independent replication, or proof of novelty.

[**Research update: what changed, how and why**](https://wizzacx.github.io/outcome-lab/update-2026-12-31.html) · [Runnable standards-backed follow-up](../research-design/EXP-040-v1/README.md)

[**Prior-art fit-gap findings**](https://wizzacx.github.io/outcome-lab/update-standards-2026-12-31.html) · [Independent operator test kit](../research-design/EXP-041-v1/README.md)

[**Research update: independent ontologies, shared transaction meaning**](https://wizzacx.github.io/outcome-lab/update-semantics-2026-12-31.html)

## Signed profile governance and recovery (EXP-046)

Actual TUF reference implementation and its direct API/bridge both correctly resolved the same fourteen secure update cases. Application policy separately prevents semantic rollback: authentic metadata cannot by itself authorize a stale mapping, or cancel an existing booking. A real child process exited after the resource committed, before acknowledgment; exact retry recovered the prior result. Explicit scope-bound cancellation released one durable booking, allowing a fresh authorized reservation. A post-score test exposed expiration during lock wait and fixed that failure. All roles remain under one local administrator. This is not OAuth token revocation, independent business deployment, physical proof or a novel trust system.

[Research update](https://wizzacx.github.io/outcome-lab/update-governance-2026-12-31.html) · [EXP-046 report](../case-studies/EXP-046-v1/index.md) · [Runnable TUF and resource test](../research-design/EXP-046-v1/README.md).

## Independent implementations and friction (EXP-044/045)

Two separately authored Python and Node services use incompatible internal vocabularies. The direct and versioned mapping profile achieve the same ordinary decisions as an existing jq comparator. The profile has **no demonstrated integration-friction advantage**. Both custom mapping paths initially refused equivalent number spellings; the naive existing-tool conversion rounded a fractional precision trap. Exact lossless ingress corrected both; all three arms achieved 144/144 in the symmetric test. The current approved-map resource receiver uses exact ingress and durable signed commitment. Independent business operators, actual human onboarding effort, and external fulfillment are not yet established. The full CI rerun also exposed a prior concurrency disconnect: a bounded real PostgreSQL before/after regression reproduced six pre-fix deadlock disconnects in 160 attempts and none after transaction-level resource locking and bounded rollback retry. [CI contention finding and raw evidence](../research-design/EXP-043-v1/ci-contention/).

[What changed, how and why](https://wizzacx.github.io/outcome-lab/update-integration-2026-12-31.html) · [EXP-044 case](../case-studies/EXP-044-v1/index.md) · [EXP-045 case](../case-studies/EXP-045-v1/index.md) · [Independent operator kit](../research-design/EXP-044-v1/OPERATOR-TRIAL.md) · **[Study-wide acceptance map](../STUDY_SCOPE.md)**.

## Cross-vocabulary reservation (EXP-043)

A buyer with an ordinary relational/JSON model and a seller with a separate RDF graph can negotiate exact time-bound reservation terms without sharing their entire internal ontology. Both a competent explicit mapping and the pinned declarative profile passed the bounded test. Ambiguous/unmapped meanings held before execution; real PostgreSQL enforced contention across distinct transaction IDs. Booking confirmation does not prove equipment pickup. [Case study](../case-studies/EXP-043-v1/index.md) · [Runnable independent checks](../research-design/EXP-043-v1/README.md).

## Integrated standards-backed lifecycle (EXP-042)

The new bounded local study compares a strong direct composition using actual A2A/MCP, RAR-shaped authority, JCS, durable merchant/receiver commitment and full in-toto verification with a portable envelope over the same controls. Both reach equivalent outcomes. The wrapper adds bytes rather than a demonstrated capability. [Case study](../case-studies/EXP-042-v1/index.md) · [Run it yourself](../research-design/EXP-042-v1/README.md).

## Adversarial commitment test (EXP-038)

A user grant is not merchant acceptance. The hardened local HTTP kernel checks both distinct signed tokens, binds their exact transaction, terms and delegation, and commits durable state before acknowledging. The regression test runs overlapping competing merchant and receiver requests alongside unauthorized direct calls. [Case study](../case-studies/EXP-038-v1/index.md) · [Frozen test design](../research-design/EXP-038-v1/PLAN.md) · [Reproduce](../infrastructure/README.md#closed-commitment-kernel)

## Verification: use what already works

[EXP-039](../case-studies/EXP-039-v1/index.md) tested a **full existing in-toto verifier**, not just whether a task completed. Two independently authored policies (manual and contract-generated) used the same established engine and signed layout/link evidence. The buyer's contract defined the obligation, not the exact answer. Both accepted valid alternative outputs, rejected a signed false witness claim, and deferred missing evidence. **48/48 each; adopt in-toto for the tested digital contracts.** The witness retrieved customer input and delivered artifacts over separate local HTTP origins, not from a receiver database. All roles still shared one test administration.

The gap is now narrower: how to bind such evidence to interoperable business commitments, enforce authority and resolve uncertainty across independently operated firms. The local adversarial test addresses merchant bypass and conflicting commitments. Its benchmark does not establish a business transaction or independent organization.

[Run the adopted verifier](../infrastructure/README.md#contract-derived-verification) · [Full reference index](https://wizzacx.github.io/outcome-lab/references.html)

## See it catch something

Imagine a business offers to check an invoice. Its rule says the total must be zero or higher. Here is the actual synthetic input from [EXP-035](../experiments/EXP-035-v1/fixtures.json):

```json
{"invoice": "demo-invoice", "total": -1}
```

The promised service is to report whether the invoice meets the rule, not to approve the invoice itself. The correct report says **invalid: total below minimum**. Now change that report after the service executes, or withhold the observation of what the service actually produced.

| Recorded case | Task-completed check | Commitment + signed observation |
| --- | --- | --- |
| Correct invalid-invoice report | Approve | Approve |
| Changed report, task still completed | Approve | **Reject** |
| Completed task, observation withheld | Approve | **Defer** |

These are three actual paired outcomes from the same invoice fixture in [the raw decision records](../experiments/EXP-035-v1/results.jsonl#L1-L6). The receiver's recorded validation is checked against the accepted terms and the returned artifact. Here, approve means the agreed **service** was fulfilled; it does not mean the invoice was valid.

[**Watch the recorded transaction replay**](https://wizzacx.github.io/outcome-lab/EXP-035-v1.html#agency-replay) · [Read the full methods and results](../case-studies/EXP-035-v1/index.md) · [Run the official SDK experiment locally](../experiments/EXP-035-v1/)

This is a controlled local trial using generated signing keys and a separately signed receiver observation under the same test administration. The baseline checks task completion only, not every verification feature of existing commerce protocols. No real invoice or payment was involved.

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

*The intended architecture now has a loopback implementation. It is not a public network or independently operated services. No central AI service is required.*

## See what the research actually established

| Measured result | What it tells us | Evidence |
| --- | --- | --- |
| 48/48 vs 48/48 | Full in-toto manual policy vs contract-derived policy; existing verifier adopted for bounded digital predicates. | [EXP-039](../case-studies/EXP-039-v1/index.md) |
| 18/18 vs 12/18 (model behavior: review) | Actual Ollama roles and official SDK control; all three unsafe model budget acceptances blocked, twelve intended effects. | [EXP-037](../case-studies/EXP-037-v1/index.md) |
| 18/18 vs 6/18 | Real merchant website discovery using official Python and TypeScript A2A SDKs; three real Chromium button journeys, 21 unique effects. | [EXP-036](../case-studies/EXP-036-v1/index.md) |
| 8/8 vs 6/8 | Actual official agency and tool SDKs, signed scoped grants, separately signed receiver observations and durable retry; each domain/repeat recorded five intended effects. | [EXP-035](../case-studies/EXP-035-v1/index.md) |
| 9/9 vs 6/9 | Two local model-backed agencies transacted a real synthetic data service; checking accepted terms and content rejected all three incomplete completed tasks. | [EXP-034](../case-studies/EXP-034-v1/index.md) |
| 20/20 vs 12/20 | Two client implementations verified the bound-observation policy across actual loopback HTTP; both recorded all twelve expected effects per domain and repeat. | [EXP-033](../case-studies/EXP-033-v1/index.md) |
| 13/13 vs 4/13 | Commitment-bound verification outperformed receipt-only classification in each matched synthetic domain and repeat. | [EXP-031](../case-studies/EXP-031-v1/index.md) |
| 10 vs 14 actual mock effects | Local receiver-bound recovery avoided four extra effects per domain and repeat when responses were lost. | [EXP-032](../case-studies/EXP-032-v1/index.md) |
| 0.008% → 3.2% | Shared evidence can defeat apparent agreement under a specified model, not an observed real-world error rate. | [EXP-010](../case-studies/EXP-010/index.md) |

Historical comparison rows above use constructed cases and weaker baselines; later EXP-039 and EXP-042–045 compare capable existing tools directly. None is a production deployment. They do not establish that we invented commitments, recovery or evidence-based verification. [See precisely what's missing and the next acceptance tests.](../ARCHITECTURE.md)

## Run the infrastructure

**Try the real merchant button locally.** [Start the local website](../infrastructure/README.md#real-local-merchant-website) and authorize the synthetic invoice service; no AI account or payment is needed. [Watch the recorded SDK transactions](https://wizzacx.github.io/outcome-lab/EXP-036-v1.html#agency-replay) on the public site without installing anything.

The [implementation](../infrastructure/) and [draft transport contract](../protocol/CONTRACT.md) are separate from the research reports. The service reuses the actual pinned UCP negotiation function rather than implementing it again; it does not claim full UCP compliance. Use the instructions in [infrastructure/README.md](../infrastructure/README.md) to reproduce the synthetic local run, [two agency experiment](../experiments/EXP-034-v1/) and [official A2A/MCP SDK adapter](../experiments/EXP-035-v1/). The agency sample uses locally installed Ollama and an A2A v0.3-shaped subset; it is not full A2A SDK conformance.

## Try it and check the evidence

No AI account, paid API or deployment is required. The signed-evidence validator requires the pinned free cryptography package. Requires Git, Python 3 and Node.js. The website demo runs in the browser.

```sh
git clone https://github.com/wizzacx/outcome-lab.git
cd outcome-lab
python3 -m pip install cryptography==50.0.0

# Check the existing public record.
python3 tools/author.py --check
python3 tools/architecture.py --check
python3 tools/knowledge.py --check

# Run software and teaching-model checks.
python3 -m unittest discover -s tests -v
node demo-test.cjs
node landing-test.cjs
node agency-replay-test.cjs

# Recompute the metrics for a released experiment from its records.
python3 tools/author.py --calculate experiments/EXP-032-v1
```

These commands verify internal consistency, hashes, matched cases and documented numeric assertions. They do not prove external literature interpretations or independently recreate the original experiments. Each versioned case includes its frozen source, fixtures, method and run command; follow the case-specific instructions to reproduce the experiment.

[Try the interactive transaction](https://wizzacx.github.io/outcome-lab/#transaction-demo) · [Explore the witness model](https://wizzacx.github.io/outcome-lab/lab.html)

## What informs the design?

The [source and claim ledger](../knowledge/README.md) records primary papers, concrete upstream repositories, pinned source versions, exact passages, what we inspected, and how each changes our technical direction. It distinguishes external claims, internally measured results and unproved hypotheses.

- [Xing et al. (2001)](https://www.csc2.ncsu.edu/faculty/mpsingh/papers/databases/ieice-xing-wan-rustogi-singh-01.pdf): decentralized business commitments and exceptions are established research, not our invention.
- [UCP reference implementation](https://github.com/Universal-Commerce-Protocol/ucp/tree/main/reference) and [ACP](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol): discovery, checkout, negotiation, order events and idempotency already have concrete specifications.
- [A2A protocol and SDK](https://github.com/a2aproject/a2a-python): reusable agent discovery, messaging and artifacts already exist; use them as transport while testing precise commitments and fulfillment.
- [in-toto attestation](https://github.com/in-toto/attestation) and [RIFL](https://web.stanford.edu/~ouster/cgi-bin/papers/rifl.pdf): compare existing evidence formats and recovery mechanisms instead of reinventing them.

The candidate gap is **independently assessed fulfillment tied to an exact accepted promise across services under failure**. Existing work may already solve it; the project must demonstrate otherwise or pursue a compatible implementation.

## Repository map

| Location | Purpose |
| --- | --- |
| [infrastructure/](../infrastructure/) | Reusable local merchant/receiver service and independent clients, including pinned upstream code |
| [protocol/](../protocol/) | Experimental transport contract and explicit deviations from existing standards |
| [docs/](../docs/) | Executive explanation and reading guide |
| [knowledge/](../knowledge/) | External sources and checked claim ledger |
| [research-design/](../research-design/) | Frozen plans, source and fixtures before experiments |
| [experiments/](../experiments/) | Immutable versioned evidence bundles, logs and metrics |
| [case-studies/](../case-studies/) | Generated technical reports and historical evidence |
| [historical-artifacts/](../historical-artifacts/) | Sanitized, replayable original source where cleared |
| [site/](../site/) | Public website and generated experiment pages |
| [tools/](../tools/) · [tests/](../tests/) | Validation, publication and regression checks |
| [ARCHITECTURE.md](../ARCHITECTURE.md) | Living component and acceptance-gate map |
| [PAPER_SPEC.md](../PAPER_SPEC.md) · [TECHNICAL_AUTHOR.md](../TECHNICAL_AUTHOR.md) | Technical writing and reproducibility rules |

## Research and contribution

The loopback exchange and official SDK adapter now work. The real merchant portal now supports ordinary software and two actual model-backed roles. Next: independently enforce delegated budgets at the receiver (not just the buyer harness), strengthen portable trust and revocation, test distinct service origins, and measure real interruptions, recovery and integration effort.

[Full executive guide](../docs/EXECUTIVE_OVERVIEW.md) · [Research decisions](../RESEARCH_DECISIONS.md) · [Research index](../RESEARCH_INDEX.md) · [Contribution guide](../CONTRIBUTING.md) · [Security boundaries](../SECURITY.md) · [Download research record](../research-archive.zip)

**Copyright © 2026 Mayank Badole.** Original project software is open source under the [Apache License 2.0](../LICENSE) to the extent of rights held by Mayank Badole. Rights in original research publications, non-code evidence and branding remain reserved where applicable. See [licensing scope](../COPYRIGHT.md), [NOTICE](../NOTICE), and [third-party terms](../infrastructure/THIRD_PARTY.md). Existing legal rights and permissions are unaffected.

<sub>Outcome Commons is a research programme. Outcome Lab is the original experiment environment.</sub>
