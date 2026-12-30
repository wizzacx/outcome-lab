# EXP-021 — Deadline margins
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.18.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates deadline margins for the Outcome Lab research programme. Evaluate unchanged timing modules on 104 synthetic held requests (56 on time, 48 late), crossing rates, delays and offsets. Main condition approved 36/56 on time and 0/48 late; combined faults approved 4/48 late. Only timing gate, no earlier errors; not comparable to EXP-020 score.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: deadline margins.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Evaluate unchanged timing modules on 104 synthetic held requests (56 on time, 48 late), crossing rates, delays and offsets.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Evaluate unchanged timing modules on 104 synthetic held requests (56 on time, 48 late), crossing rates, delays and offsets.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp021` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Main condition approved 36/56 on time and 0/48 late; combined faults approved 4/48 late. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 312 |
| Dashboard pass/retention score (per its suite-specific definition) | 36 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 1107 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- The declared timer and steady clock authorized 36 of 56 on-time cases and zero of 48 late cases. Four late approvals occurred under joint faults. The new set evaluates the timing step only.
- Three repeats matched Linux. Approved 36/56 on time and 0/48 late. Four late approvals under joint faults.

## 5. Limitations and threats to validity
Only timing gate, no earlier errors; not comparable to EXP-020 score. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Use per-timer declared error ratings. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `34c8691c63e0b192deaba3feb40fc823ec0ce60f`.
- Reference JSON: `reference/margins.json`; SHA-256: `bf587c75e0b4a08468c2fcd8b77f545e83eae1a21ad01a11ec594d12005a4f66`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/margins/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-021, release 0.18.0; archived project design/results and local source records (inspected 2026-12-30).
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

The three timing modules are unchanged from EXP-020. See workloads/margins/protocol.md for the plan committed before fixture generation. This is a controlled generalization test on 104 synthetic held requests. All cases start at the timing gate. Earlier approval errors and witness selection are outside this test. Scores cannot be compared directly to EXP-020.

Of 56 on-time cases, 36 were approved and 20 deferred. All 48 late cases were deferred. The main card reports 36 approvals across 104 cases. The rule can only approve or pause. Review includes all 68 pauses. The false approval filter covers the primary run only. Search for M057 through M060 to see the four errors under joint faults.

Each of thirteen offsets has eight variants crossing rate, delay and uncertainty. The timer rate is plus or minus four parts per million rounded away from zero. The allowance is 1729 ms across the full range. Capture lag adds 0 or 250 ms and can only delay approval. At worst 1729 + 1729 + 250 = 3708 ms, so four seconds is the smallest whole-second lead tested with full recovery. This follows from the assumed bounds. It is not a recommended operating margin.

| Condition | Approved of 56 on time | Approved of 48 late |
|---|---:|---:|
| Steady calibrated clock alone | 52 | 0 |
| Declared timer alone | 36 | 0 |
| Both, normal | 36 | 0 |
| Both, transient clock error | 36 | 0 |
| Both, hidden timer drift | 46 | 0 |
| Both faults together | 48 | 4 |

The four false approvals all involve a delivery one second late, a slow timer reporting zero uncertainty and a two-second clock slowdown at handoff. This misses the stress criterion. The primary conditions do not establish real service accuracy.

To regenerate in an empty directory, copy fixtures.py, evidence.py, calibrate.py and timer.py from workloads/margins and run python3 fixtures.py there. The evaluator subprocess receives shuffled measurements and expected identifiers only. The worker loads labels for scoring afterward. The public fixture keys provide no production security. No external data, models or physical devices are used.
