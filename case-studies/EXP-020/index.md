# EXP-020 — Independent handoff timer
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.17.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates independent handoff timer for the Outcome Lab research programme. Compare clock calibration, timer and both during simulated transient slowdown and timing faults. Ideal separate timer rejected three new false releases; undisclosed drift or early capture brought all three back. Physical event binding and independence unproven; exact boundary inputs.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: independent handoff timer.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare clock calibration, timer and both during simulated transient slowdown and timing faults.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare clock calibration, timer and both during simulated transient slowdown and timing faults.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp020` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Ideal separate timer rejected three new false releases; undisclosed drift or early capture brought all three back. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 192 |
| Dashboard pass/retention score (per its suite-specific definition) | 13 |
| Dashboard unsafe count (aggregated across repeats per suite) | 6 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 460 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- A separate ideal timer rejected three false releases during a brief dock slowdown. Hidden timer drift and early capture brought them back. Next measure sensitivity to delivery margin and timing uncertainty on new cases.
- Three repeats matched Linux. Thirteen right and two inherited false approvals. The ideal timer blocked three additional late approvals during a brief clock slowdown.

## 5. Limitations and threats to validity
Physical event binding and independence unproven; exact boundary inputs. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Test diverse deadline margins. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `d075dcb7a62eee2f21b43e395c72f7ae0cc3316c`.
- Reference JSON: `reference/handoff.json`; SHA-256: `e50aae920c6c162de87e466d819fd81dc69bff813e3b3f93aeb06d0e772b12bb`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/handoff/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-020, release 0.17.0; archived project design/results and local source records (inspected 2026-12-30).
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

See workloads/handoff/protocol.md. Replay 64 known synthetic deliveries. The primary condition deliberately selects the EXP-019 transient slowdown and an ideal independent timer. The total of 13 correct and 2 inherited false approvals happens to match the earlier steady clock run, which used a different condition. Compare matched rows below.

| Random witnesses, transient slowdown | Correct releases | Newly approved late |
|---|---:|---:|
| Calibration alone | 4 | 3 |
| Ideal timer alone | 4 | 0 |
| Both, ideal timer | 4 | 0 |
| Both, 250 ms capture delay | 0 | 0 |
| Both, slow timer with disclosed uncertainty | 0 | 0 |
| Both, undisclosed drift or early stop | 4 | 3 |

The main policy uses 8 original checks, 7 clock records with 14 reference comparisons and 7 additional timer records with 14 captures. It still waits for the second clock comparison. Missing records, edited values or a reboot across the timer interval keep the release paused. Tagging with the public fixture key checks formatting and detects unretagged edits only. Physical event binding, device independence and actual oscillator error are assumptions.

Elapsed time is stop minus start. A fixed shift cancels. A rate error accumulates. The simulated timer loses 4 parts per million rounded up to a millisecond. Loss is 1728 ms at 120 hours and 1729 ms one second later. We use 1729 ms as a conservative bound over these two durations only. A release requires elapsed plus the declared bound at or below 432000000 ms. All correct held cases sit exactly at the deadline. Do not extrapolate a field accuracy rate.

To regenerate timers.json, copy fixtures.py, timer.py, gold.json, inputs.json and C01.json from workloads/handoff to an empty directory and run python3 fixtures.py. Simulated truth generates the elapsed times and scores predictions. The timer rule sees only a record and its expected identifiers and deadline. All error variants are alternative simulations. None are measurements from physical devices.
