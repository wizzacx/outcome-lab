# EXP-017 — Approval guards
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.14.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates approval guards for the Outcome Lab research programme. Hold displaced approvals and tie-based recoveries relative to shared eight-check selection. Both holds blocked three additional erroneous approvals but lost four correct ones; fixed draw 9 right, 2 inherited false approvals. Subset guarantee by construction, not proof of original approvals.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: approval guards.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Hold displaced approvals and tie-based recoveries relative to shared eight-check selection.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Hold displaced approvals and tie-based recoveries relative to shared eight-check selection.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp017` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Both holds blocked three additional erroneous approvals but lost four correct ones; fixed draw 9 right, 2 inherited false approvals. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 9 |
| Dashboard unsafe count (aggregated across repeats per suite) | 6 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 390 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Two fixed errors came from lost checks, one from a tie, and two were inherited. Both holds blocked the three additions but also blocked four correct decisions. Test stronger evidence on the paused cases next.
- Three repeats matched Linux. Holds blocked three additional false approvals but paused four correct decisions. Nine right, two inherited false approvals.

## 5. Limitations and threats to validity
Subset guarantee by construction, not proof of original approvals. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Add stronger independent evidence to resolve holds. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `f1c00b4911e9e0c2a3430dd0da628c9a987759e9`.
- Reference JSON: `reference/guards.json`; SHA-256: `64e897d1ffa00212eb20656df5cc70c2d4c0136fd6a1e0e12a961a7d2e7754c6`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/guards/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-017, release 0.14.0; archived project design/results and local source records (inspected 2026-12-30).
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

See workloads/guards/protocol.md. This regression reuses the 64 synthetic deliveries, receipts and three schedules. The eight-check comparator spends all requests on approvals. The split retains four of those checks and moves four to disagreements. The simulation computes alternative readings offline. Each deployed policy would request eight. A moved approval is held without looking at its unrequested reading.

In the fixed random draw, L30 and L38 were already false approvals. L46 and L59 lost their checks. L32 was approved by the deciding vote. Both holds stopped the latter three, but 13 correct decisions fell to 9, 4 false late stayed and 42 deferrals became 49.

Across paired selections each of 13 approvals has probability 4/13 retained, 4/13 displaced and 5/13 unchecked in both. Each of 7 disagreements has probability 4/7 checked. These weights give exact means including transitions. The reference JSON stores fractions in the first case. The dashboard rounds after calculation.

| Random errors | Right | False approvals | False late | Deferred |
|---|---:|---:|---:|---:|
| Eight approval checks | 8.77 | 3.31 | 4 | 47.92 |
| Four plus four | 12.24 | 6.30 | 4 | 41.46 |
| Hold displaced approvals | 10.40 | 4.14 | 4 | 45.46 |
| Hold on-time tie results | 10.53 | 5.15 | 4 | 44.32 |
| Both holds | 8.68 | 3.00 | 4 | 48.32 |

The combined policy can approve only an unchanged approval or one that kept its check, so its approvals form a subset of the comparator's approvals. That containment is enforced by construction. It says nothing about the truth of inherited approvals. Under stress false late rose from 4 to 5.71. No promotion. Distinct observations and accurate source receipts remain simulation assumptions.
