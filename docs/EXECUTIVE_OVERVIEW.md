# Outcome Commons
### Research toward an Internet of Verifiable Outcomes

**Project lead:** Mayank Badole

[**Architecture and progress**](../ARCHITECTURE.md) · [Visual architecture map](https://wizzacx.github.io/outcome-lab/architecture.html) · [Explore the research lab](https://wizzacx.github.io/outcome-lab/) · [Try an interactive experiment](https://wizzacx.github.io/outcome-lab/lab.html) · [Read the technical case studies](https://wizzacx.github.io/outcome-lab/#experiments) · [Research standard](../PAPER_SPEC.md) · [Download the research record](../research-archive.zip)

> **Mission:** Investigate whether independent AI agents and software can understand each other's intentions, make clear commitments, complete work together, and provide trustworthy evidence that the promised outcome actually happened.

**Living status:** the first reusable loopback service implementation is now in [infrastructure/](../infrastructure/) and [protocol/](../protocol/). See [EXP-033](../case-studies/EXP-033-v1/index.md) and the living [architecture](../ARCHITECTURE.md) for current progress. [EXP-034](../case-studies/EXP-034-v1/index.md) adds two local AI agency roles which actually transact a synthetic data-cleaning service using A2A-style messages. A completion-only policy accepted three incomplete outputs; outcome verification rejected all three. [EXP-035](../case-studies/EXP-035-v1/index.md) uses the actual official A2A and MCP SDKs, signed scoped grants, a separate persistent service receiver and a separate signing observer. The earlier material below remains an introduction to the research history.

**Status: exploratory research, not an approved internet standard, a production security system, or a demonstrated invention.** The original local experiment environment is called Outcome Lab. Outcome Commons is its public research programme and interactive publication.

---


### The end goal: a universal service entry point

A business website could opt in by showing a recognizable **Connect an agent** button. Behind that button, a machine-readable service profile would let any authorized client discover the business's capabilities, agree to the exact terms, execute an authorized service transaction, and obtain traceable evidence linking the result to the accepted promise.

The protocol must work with ordinary software **without an AI model**. AI assistants, including local Ollama, are optional clients and research collaborators. Scalability, merchant-local control, security, interoperability and explicit user consent are requirements, not afterthoughts.

WebMCP, UCP, ACP and AP2 already cover substantial pieces of this vision. Our candidate research gap concerns verifiable fulfillment across independent services and domains; we will compare existing standards before proposing a new one. [Read the full protocol research agenda and scalability plan](../PROTOCOL_RESEARCH.md).

## Where are we toward the goal?

**Component validation, not deployed infrastructure.** The living [architecture and evidence map](../ARCHITECTURE.md) connects every published experiment to an engineering decision, the proposed component it informs, what is missing, and the acceptance test needed to move forward. [Open the visual map](https://wizzacx.github.io/outcome-lab/architecture.html). Progress is assessed by demonstrated capabilities, not experiment count.

**Current finding:** independent local Python/Node implementations with different vocabularies match existing jq transformations. A versioned profile has not demonstrated lower integration friction. The exact numeric ingress correction improves both custom and existing mechanisms; the gap remains unestablished until independent operators measure onboarding and real fulfillment. [Study coverage and acceptance tests](../STUDY_SCOPE.md) · [Latest results](UPDATE-2026-12-31-INTEGRATION.md).

**Governance finding:** actual TUF already secures signed mapping-policy updates. The separate transaction boundary must reject semantically older policy epochs, distinguish revocation from cancellation, and safely recover when a child exits before an acknowledgment. The local test also exposed expiry while waiting for a database lock; [correction and evidence](UPDATE-2026-12-31-GOVERNANCE.md). Actual Ory Hydra live token revocation/introspection is now exercised in a separate synthetic machine-client probe, but effect-bound authority revocation and independently administered firms remain open. [Current authority finding](UPDATE-2026-12-31-AUTHORITY.md).

## 1. The big idea, explained simply

Imagine you ask a group of digital assistants to arrange a shipment of 100 kilograms of goods to Germany, deliver it within five days, and spend less than US$500.

One assistant finds a carrier. Another checks customs. A third tracks delivery. A fourth checks the bill.

They might all say the job is finished. But how do you know?

- Did they all understand the same requirements?
- Did the carrier agree to the price and deadline you approved?
- Were those promises changed along the way?
- Did the goods arrive, or did several assistants simply repeat a false report?
- If something went wrong, which promise was broken, and who was responsible?

Today, many systems can communicate, search and carry out tasks. Our question is whether there is a reusable layer for **meaning, commitments, evidence and accountability** across systems that do not belong to the same company.

We are investigating the missing pieces, not assuming that all of this is new.

## 2. Why this could matter

The web made it possible for almost anyone to publish and retrieve information. Common rules let different browsers and web servers communicate without having to know which company built them.

A future of autonomous software may need similar shared rules for getting things done. Imagine services that can cooperate across organizations without a person manually connecting every tool, then present clear evidence of the result.

This could help with many everyday tasks: booking an event, comparing suppliers, coordinating a repair, or delivering a verified software update. In higher-stakes settings, evidence quality, authorization, privacy and failure handling matter even more.

**The ambition is infrastructure, not another chatbot.** That ambition is a research hypothesis. It will be meaningful only if we demonstrate a capability existing approaches cannot already provide adequately, and independent developers can implement it.

## 3. What are we trying to establish?

| Layer | Plain-language question | Proposed research direction |
|---|---|---|
| Understand | Do we mean the same thing? | Represent human requirements in explicit, machine-checkable terms. |
| Agree | What exactly did we promise? | Record the exact terms, identities, approvals, versions and expiry. |
| Act | Can independent systems work together? | Coordinate authorized execution through existing protocols wherever possible. |
| Prove | How do we know the work happened? | Check evidence, its origin, independence, freshness and consistency; refuse to guess. |
| Account | What if work fails? | Trace broken commitments, conflicting evidence, responsibility and review paths. |

A **protocol** is a shared set of rules and message formats. A **commitment** is an explicit promise to do something under particular conditions. **Evidence** is a record that supports or contradicts a claim. An **outcome** is the actual result, not simply a message saying something was done.

Proof depends on the kind of outcome. A software file's hash can be compared with a known expected value. A physical shipment needs trustworthy observations of the physical world. A signature can establish who made an assertion, but cannot by itself establish that the assertion is true. Where the evidence is insufficient, the system must be able to say **unknown** rather than pretend.

## 4. How it differs from existing technology

We start with existing work rather than reinventing it.

- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) standardizes how AI applications connect to tools and context.
- [Agent2Agent (A2A)](https://a2a-protocol.org/) addresses communication between agents.
- [W3C PROV](https://www.w3.org/TR/prov-dm/) describes provenance: how information was produced, by whom and from which sources.
- The [IETF Agentic Overlay Network architecture draft](https://datatracker.ietf.org/doc/draft-xu-agentic-overlay-network-architecture/) investigates discovery, identity, policy and auditability across agent networks. It is a draft, not an established internet standard.
- [Data-fusion research](https://arxiv.org/abs/1503.00310) already studies how to reconcile competing and dependent sources.

These are important building blocks and potential baselines. Our candidate research gap is the **end-to-end relationship between a specific accepted promise and independently justified outcome evidence when multiple providers, incomplete information and shared failures are involved**.

That gap has not yet been established as novel. We will compare existing specifications, algorithms and implementations directly, and abandon or narrow the hypothesis if an existing approach already solves it.

## 5. What have we learned so far?

The historical archive covers EXP-001 through EXP-030. These are exploratory studies, mainly synthetic fixtures and deterministic Python simulations; early experiments also used a local model. Failed tests and deferred decisions remain visible.

| Research phase | Experiments | What the evidence supports |
|---|---|---|
| Understanding and compatibility | [001–004](https://wizzacx.github.io/outcome-lab/EXP-001.html) | Small meaning-matching tests worked. Hybrid extraction exposed failures; exact rule checks are valuable. |
| Agreement | [005](https://wizzacx.github.io/outcome-lab/EXP-005.html) | 32 synthetic commitment scenarios matched across three repeats. The receipt records agreement, not actual delivery. |
| Verification | [006–009](https://wizzacx.github.io/outcome-lab/EXP-006.html) | More independent evidence can reject wrong approvals but often increases deferrals. |
| Dependency and evidence quality | [010–017](https://wizzacx.github.io/outcome-lab/EXP-010.html) | Correlated errors and misleading origin information can defeat agreement rules. |
| Timing, calibration and shared faults | [018–028](https://wizzacx.github.io/outcome-lab/EXP-018.html) | Conservative safeguards helped in particular simulations; hidden common faults defeated optimistic checks. |
| Voting and missing reports | [029–030](https://wizzacx.github.io/outcome-lab/EXP-030.html) | Fixed two-witness approval retains some availability without accepting late cases under the stated one-fault assumption. Two faulty witnesses still caused failures. |

### A result you can explore yourself

Suppose three witnesses are each 95% accurate. If they independently observe an event, the chance of all making the same error is small. If all look at the same incorrect clock, that single error may be repeated three times.

In [EXP-010](https://wizzacx.github.io/outcome-lab/EXP-010.html), the strict approval rule's calculated false-approval probability among late deliveries rose from **0.008%** with independent reports to **3.2%** when all reports shared the same reading. This is a 400-fold difference **under the experiment's specified model**, not an estimate of real-world shipping risk.

[**Change the assumptions in the interactive lab →**](https://wizzacx.github.io/outcome-lab/lab.html)

This is why agreement alone is not enough. We must know where the evidence came from, what assumptions a decision relies on and what happens when those assumptions fail.

### Where we are now

[EXP-031](https://wizzacx.github.io/outcome-lab/EXP-031-v1.html) tested the same commitment-bound rules in two synthetic service domains. The candidate correctly classified all thirteen cases per domain and repeat, while the receipt-only baseline classified four. Python and JavaScript matched on all candidate decisions; this is same-project implementation agreement, not third-party replication.

[EXP-032](https://wizzacx.github.io/outcome-lab/EXP-032-v1.html) tested a different problem: interrupted execution. Both policies matched all twelve expected dispositions per domain and repeat, but a merchant-local retry rule committed four more effects than the ten expected. The cooperative receiver-bound rule committed exactly the ten expected mock effects with no extras, and deferred the noncooperative uncertain case. These are local persistent database and subprocess tests, not independently operated services or a novel distributed-systems mechanism.

See the living [research index](../RESEARCH_INDEX.md) for later releases.

EXP-030 used 312 synthetic shipment cases, 168 on-time and 144 late, across missing-report and fault conditions. The latest saved local run matched the Linux reference across three repeats. It remains marked **Review**: a fixed threshold of two votes prevented false on-time approvals with at most one faulty witness under the assumed model, but two faulty witnesses allowed ten distinct late cases through.

No validated real-world safety, physical independence, complete interoperable specification, novelty, outside replication, adoption, or commercial readiness has been established.

## 6. What the public lab contains

The website has two distinct jobs:

1. **Let everyone understand and explore the science.** Start with the mission, try the browser-based model, search studies and read their findings and limitations in plain language.
2. **Let a technical reader inspect the evidence.** Each experiment has a numbered, versioned case study, methodology, results, primary references, limitations, machine-readable metrics and artifact inventory.

The browser simulation runs locally in your browser and calculates an explicitly documented mathematical model. It does not execute the original Python/Ollama lab, contact AI APIs, or fabricate new experimental results. The original research environment is a separate local lab. When original code, configs and reference data have been verified and sanitized, we will release appropriate research artifacts so others can reproduce them.

### Explore this repository

- [Case studies and machine-readable metrics](../case-studies/) — historical records organized by experiment ID.
- [Experiment catalog](../catalog.json) — structured index of findings and limitations.
- [PAPER_SPEC.md](../PAPER_SPEC.md) — required technical documentation, evidence and release rules.
- [Public website](https://wizzacx.github.io/outcome-lab/) — reader-friendly interface.
- [Download archive](../research-archive.zip) — retrospective report sources and metric summaries.

Original raw experiment files remain private until reviewed for safety, licensing and identifying details. Original project software is open source under [Apache 2.0](../LICENSE), with Mayank Badole’s attribution. Original research publications, non-code evidence and branding remain reserved where applicable. See [licensing scope](../COPYRIGHT.md) and separate terms for third-party materials.

## 7. How the science works

An automated research and technical-writing process continues in bounded sessions. [Technical author and hard evidence gate](../TECHNICAL_AUTHOR.md) explains the Copilot profile, automatic publication and the exact artifact contract. [Live research index](../RESEARCH_INDEX.md) tracks additional versioned submissions.

1. **Research:** Find relevant earlier inventions, standards and evidence. Write a precise question that can be proven wrong.
2. **Design:** Choose a baseline, set inputs, conditions, thresholds and a stopping rule before running the experiment.
3. **Run:** Save the actual code version, settings, logs, results, operating environment and commands.
4. **Evaluate:** Compare candidates against the baseline; count incorrect approvals, missed approvals and undecided cases. Report uncertainty or state why it does not apply.
5. **Document:** Write methods and results first. Write the conclusion, introduction and abstract only after checking what was actually observed.
6. **Release:** Audit claims, sources, code and public artifacts; publish the versioned case study and metrics in the public lab; preserve earlier versions and failures.

The writing rulebook draws from ACM and IEEE author templates, NeurIPS and ICML instructions, ACM artifact review, SIGPLAN empirical evaluation, Joelle Pineau's reproducibility checklist, Simon Peyton Jones, Jennifer Widom and Justin Zobel. The full source links and actual checklist are in [PAPER_SPEC.md](../PAPER_SPEC.md).

Automation is a tool, not scientific authority. Published case studies disclose AI assistance and review status; independent review and reproduction remain distinct milestones. No constant stream of invented results or automatic claims of breakthroughs is permitted.

## 8. Roadmap: what would count as success?

Read the [research director decision record](../RESEARCH_DECISIONS.md) for the concrete existing-standards comparison and foundational-technology tests. The [EXP-030 reproducibility supplement](../historical-artifacts/EXP-030-v0.27.0/README.md) includes original synthetic fixtures and evaluator with a verified read-only replay.

| Gate | Evidence required | Status |
|---|---|---|
| A. Establish the problem | Map existing standards, prior art and limitations; identify a precise unresolved problem. | In progress |
| B. Build and test narrow components | Reproducible compatibility, commitment and outcome-verification experiments; publish negative results. | Early prototypes available; incomplete |
| C. Evaluate a robust protocol | Authenticated reports, explicit assumptions, replay/duplicate handling, delayed reports, conflicting evidence, and adversarial failure boundaries. | EXP-031–032 synthetic evidence and recovery checks passed; network concurrency and other boundaries untested. |
| D. Test a second domain | Reuse the same protocol for an independent software-build verification task or another domain, not only shipment timelines. | Two synthetic service domains tested; separate real services untested. |
| E. Demonstrate interoperability | At least two independently implemented clients exchange and verify commitments using the same public specification. | Python and JavaScript candidate decisions matched in EXP-031; networked exchange and independently authored specification implementation not demonstrated |
| F. Independent evaluation | Reproduce results without relying on the original researcher or one AI provider; document scalability, privacy and misuse risks. | Not demonstrated |

The immediate work is to establish a verifiable technical foundation, not to market a new standard. The research can succeed by proving a genuine gap, or by showing that existing standards already solve the problem and redirecting our effort.

## 9. Who is this for?

Everyone curious about the future of AI and the internet. You do not need to know Python to read the experiments or try the browser explorer. Researchers, engineers and students can examine the technical case studies and challenge their assumptions.

Questions, corrections and counterexamples are welcome through [GitHub Issues](https://github.com/wizzacx/outcome-lab/issues). Please distinguish a reproduction, a new experiment, a critique and a speculative proposal. Do not post secrets or personal data.

**The guiding question:** Can we give autonomous software the shared rules it needs to make reliable, accountable commitments across the internet, while making it clear when we do not know whether a promise was kept?

That is the work. Everything else must be proven.
