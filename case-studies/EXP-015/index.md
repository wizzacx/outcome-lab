# EXP-015 — Review budget allocation
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.12.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates review budget allocation for the Outcome Lab research programme. Assign eight checks uniformly or to proposed approvals first; evaluate fixed draw and selection expectations. Random priority expectation 8.77 correct, 3.31 false approvals; fixed draw 10 right, 2 false approvals. Preservation target missed. Request cost only; fixed error scenarios, not field costs.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: review budget allocation.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Assign eight checks uniformly or to proposed approvals first; evaluate fixed draw and selection expectations.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Assign eight checks uniformly or to proposed approvals first; evaluate fixed draw and selection expectations.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp015` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Random priority expectation 8.77 correct, 3.31 false approvals; fixed draw 10 right, 2 false approvals. Preservation target missed. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 10 |
| Dashboard unsafe count (aggregated across repeats per suite) | 6 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 367 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Approval priority reduced expected false approvals but missed the correct decision target under random errors. The individual draw was unusually favorable. Next test if additional independent evidence can recover deferred decisions within budget.
- Three repeats matched Linux. The fixed draw got 10 right and 2 false approvals. Averages for priority under random errors were 8.77 and 3.31.

## 5. Limitations and threats to validity
Request cost only; fixed error scenarios, not field costs. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Compare allocation to held disagreements. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `2e86594ecc2aab9fa15034e7796dcde72ecf44dc`.
- Reference JSON: `reference/budget.json`; SHA-256: `1256e7e8a0c37ff2e484fbd66409e360018d1580b60be645d731e80b22dfdbfd`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/budget/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-015, release 0.12.0; archived project design/results and local source records (inspected 2026-12-30).
2. Outcome Lab, v0.27.0 archive, `README.md` and `docs/project.json` (internal source records).
3. W3C, [PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/), 2013.
4. Dong and Srivastava, [Data Fusion: Resolving Conflicts from Multiple Sources](https://arxiv.org/abs/1503.00310), 2015.
5. Xu et al., [Architecture for Agentic Overlay Networks](https://datatracker.ietf.org/doc/draft-xu-agentic-overlay-network-architecture/), Internet-Draft, accessed 2026-12-30.
6. Outcome Lab, [PAPER_SPEC](../../PAPER_SPEC.md), v1.0, 2026.

## 10. Artifact checklist
| Criterion | Status / reason |
|---|---|
| Scoped question and result | Yes, bounded to archived evidence |
| Frozen protocol and primary metrics | Partial; original design record cited where available |
| Baselines and comparison to existing systems | Partial; internal comparison only, separate prior-art benchmarking needed |
| Raw data and source availability | Partial; originals remain local, hash where verified |
| Software/environment and reproduction | Partial; original run metadata, entry point and reference hash recorded |
| Uncertainty, repeats and limitations | Partial; repeat evidence and scope disclosed, no population inference |
| Independent implementation or replication | No |
| Public release clearance and human review | Pending |
| Authorship and assistance | AI-assisted retrospective drafting; human review not yet recorded |

## Appendix A: Archived experiment description

The following technical detail is retained from the original project record [2], not a fresh test or independent result. It includes design decisions, stress conditions and limitations.

The main score uses a single fixed draw. Of 64 synthetic cases, 21 have a decision the veto can affect. Of those, 13 would be approved. The local process selects eight using only the initial labels. The same tie order is used for both rules. Each rule and error pattern is a separate simulation. The worker also evaluates every potential check offline to measure alternative allocations. No live witnesses are contacted. See workloads/budget/protocol.md.

For the uniform lottery, each decision has probability 8/21 of a check. Approval priority gives each approval probability 8/13 and all other cases zero. For any outcome, add the probability of a check times its checked indicator plus the remaining probability times its original indicator. These means average over selection only. Both EXP-014 error schedules stay fixed.

| Pattern | Allocation | Right | False on-time | False late | Deferred |
|---|---|---:|---:|---:|---:|
| Either | None | 10 | 7 | 4 | 43 |
| Random | Lottery | 8.86 | 4.71 | 2.48 | 47.95 |
| Random | Approvals first | 8.77 | 3.31 | 4 | 47.92 |
| Clustered | Lottery | 10 | 5.86 | 4 | 44.14 |
| Clustered | Approvals first | 10 | 5.15 | 4 | 44.85 |

The fixed priority draw with random errors produced 10 correct, 2 false approvals, 4 false late and 48 deferred. That overstates the average benefit. Priority missed the preservation target. Also consider the rise in false late decisions relative to a lottery. Budgets represent counts only. These results do not establish real-world costs, accuracy or independence.
