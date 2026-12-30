# EXP-016 — Recovery allocation
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.13.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates recovery allocation for the Outcome Lab research programme. Reassign eight checks across proposed approvals and independent disagreements, separately analyze stress schedules. Random 4+4 expectation 12.24 right, 6.30 false approvals; fixed draw 13 right, 5 false approvals; no allocation met all targets. Synthetic replay, selection effects and concentrated errors.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: recovery allocation.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Reassign eight checks across proposed approvals and independent disagreements, separately analyze stress schedules.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Reassign eight checks across proposed approvals and independent disagreements, separately analyze stress schedules.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp016` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Random 4+4 expectation 12.24 right, 6.30 false approvals; fixed draw 13 right, 5 false approvals; no allocation met all targets. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 13 |
| Dashboard unsafe count (aggregated across repeats per suite) | 15 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 398 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Four checks per group raised correct decisions to 12.24 under random errors and increased false approvals to 6.30. No split met all targets. Next isolate the cost of moving checks from approvals versus errors introduced in recovered decisions.
- All three repeats matched Linux. Fixed four plus four gave 13 right, 5 false approvals. No alternative met all targets.

## 5. Limitations and threats to validity
Synthetic replay, selection effects and concentrated errors. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Trace newly introduced false approvals. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `ae2cfb5a5b675a5e3fbcc91f359d6454feb4da60`.
- Reference JSON: `reference/recovery.json`; SHA-256: `e56f2acb89e9c1f82557706ec2f4c73558b03939d6c3a2d2793c6913088b1b94`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/recovery/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-016, release 0.13.0; archived project design/results and local source records (inspected 2026-12-30).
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

Read workloads/recovery/protocol.md for the frozen plan. The same 64 synthetic deliveries include 13 proposed approvals, 8 proposed late decisions, 7 disagreements between separate sources and 36 linked pairs. Only approvals and independent disagreements compete for checks. We assume accurate source identities. All costs are measured in requests. The simulation scores alternative readings offline after selection.

The main dashboard uses four checks per group with random witness errors. The fixed draw gave 13 right, 5 false approvals, 4 false late and 42 deferred. For comparison the unverified pair gave 10, 7, 4 and 43.

For each split k, a disagreement has probability k/7 of being checked. An approval has probability (8-k)/13. The worker weights each checked and unchecked outcome by these probabilities and sums exact fractions. Both original error schedules remain fixed. A third stress schedule deliberately puts seven of eight errors on the disagreements, preserving four errors per true class. To regenerate stress.json, run stress.py alongside gold.json in an empty directory.

| Error pattern | Checks on disagreements | Right | False approvals | False late | Deferred |
|---|---:|---:|---:|---:|---:|
| Random | 0 | 8.77 | 3.31 | 4 | 47.92 |
| Random | 4 | 12.24 | 6.30 | 4 | 41.46 |
| Original clustered | 0 | 10 | 5.15 | 4 | 44.85 |
| Original clustered | 4 | 14 | 6.08 | 4 | 39.92 |
| Disagreement stress | 0 | 10 | 2.69 | 4 | 47.31 |
| Disagreement stress | 4 | 10 | 7.13 | 5.71 | 41.15 |

No positive allocation met the frozen gate. Under random errors, moving four checks leaves 24/13 additional false approvals unchecked and creates 8/7 new ones through tie breaking. Under disagreement stress the third witness is wrong on every tie. This is a deliberate stress test on known inputs. The scenarios give no estimate of field reliability.
