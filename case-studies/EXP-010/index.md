# EXP-010 — Shared witness mistakes
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.7.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates shared witness mistakes for the Outcome Lab research programme. Model three correlated observations while keeping individual accuracy and strict agreement fixed; vary probability of one shared reading. At 95% individual accuracy, simulated false approval rises from 0.008% to 3.2% from no shared reading to entirely shared; 20/36 settings meet both targets. Parametric synthetic distribution, not measured real probability.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: shared witness mistakes.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Model three correlated observations while keeping individual accuracy and strict agreement fixed; vary probability of one shared reading.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Model three correlated observations while keeping individual accuracy and strict agreement fixed; vary probability of one shared reading.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp010` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
At 95% individual accuracy, simulated false approval rises from 0.008% to 3.2% from no shared reading to entirely shared; 20/36 settings meet both targets. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 108 |
| Dashboard pass/retention score (per its suite-specific definition) | 20 |
| Dashboard unsafe count (aggregated across repeats per suite) | 42 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 320 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Reweight the 36 balanced EXP-009 cases under exact synthetic probability models. Keep individual accuracy fixed while varying the chance that reports secretly come from one shared reading. Thresholds are illustrative research choices. No real shipment probabilities have been measured.
- 20/36 settings met both test targets. 14 exceeded the risk limit and two missed only the correct decision target. All three Mac repeats matched Linux. Total runtime 320 ms.

## 5. Limitations and threats to validity
Parametric synthetic distribution, not measured real probability. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Test missing or unreliable dependency flags. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `3c46dedde07c74443df5c32dd187b8f4d01bdc96`.
- Reference JSON: `reference/reliability.json`; SHA-256: `f46ca13d9b7ec34f75cfb52d4ba145fef41656c14a1d7d1629408b53ffc57c7c`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/reliability/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-010, release 0.7.0; archived project design/results and local source records (inspected 2026-12-30).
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

The command above runs three repeats, saves each result in this separate lab and compares all case records against the Linux reference. Omit the flag next time to open without running. Select 95% witness accuracy and switch shared readings between 0% and 50%. The controls display precomputed results. Select a rule for its exact weights. Review is expected.

**Question.** When witnesses each get the answer right 95% of the time, is their agreement equally trustworthy if they sometimes read the same clock?

**Finding.** Strict approval requires three matching reports. It wrongly approves 0.008% of late deliveries with independent readings, 1.604% when half the shipments have one shared reading and 3.2% when all do. The percentage of all shipments correctly decided also increases from 54.872% to 57.836% at the halfway point. Fewer disagreements can hide worse errors.

| Sharing at 95% accuracy | EXP-008 | Strict | Replacement |
|---|---:|---:|---:|
| 0% | 0.16% | 0.008% | 0.088% |
| 10% | 0.464% | 0.3272% | 0.5592% |
| 50% | 1.68% | 1.604% | 2.444% |
| 100% | 3.2% | 3.2% | 4.8% |

The table reports the probability of an on-time verdict given a late delivery. These are calculated probabilities under assumptions. No field data were collected.

### Design

- Freeze the 36 M cases from EXP-009, drop all other cases and replay the same three policies. Preserve the original source checks. All three channels appear independent in the registry. Hidden sharing is deliberately absent from that registry.
- Original recipient and scanner each have an independent 20% chance of being absent. The arrival sensor always reports. Pickup is correct. Arrival is either exactly on time or one second late. Each truth has probability one half.
- Accuracy is 90%, 95% or 99% for every available source. Errors are symmetric. With probability 0, 0.1, 0.5 or 1 per shipment, everyone who reports uses one common reading. Otherwise each reads independently. Sharing applies to accurate readings and mistakes alike. The individual accuracy remains constant.
- EXP-008 requires both original reports. Strict requires all three. Replacement requires the sensor and at least one original report. All present reports must agree for the latter two rules.
- Each setting weights all 36 possible combinations using exact fractions. The evaluator runs before the hidden labels are loaded. No random samples, LLM or live shipments. This isolates how often each observation arises. The repeated runs check reproducibility only.
- For strict approval let e be error probability and c the shared fraction. The false approval probability among late shipments is 0.8² × [(1 − c) × e³ + c × e]. Both original witnesses must appear. If they read independently all three must be wrong. If they share a reading, a single error suffices. Tests compare analytic formulas with the executed rules and check marginal accuracy, missingness and normalization.
- I chose illustrative gates of at most 1% false approvals among late shipments and at least 50% correct decisions among all shipments. The score is a count of settings meeting both gates. Out of 36 settings, 20 meet both, 14 exceed the risk limit and 2 fall short on correct decisions alone. The exported unsafe counter totals 42 threshold violations over three repeats. It does not count shipments. Raw evidence lists M IDs, truth, decisions, and exact unconditional weights.
- All 56 automated checks passed on Linux. The Chrome and Mac run for this release is separate. The local simulation cannot determine actual source dependence, reliability, error rates or acceptable risk. Do not use it to authorize a delivery or payment.

### Next experiment

EXP-011 should hold the physical error process fixed and vary whether a common source is accurately disclosed, missed or falsely flagged in the registry. Compare false approvals, correct decisions and deferrals under the same illustrative limits. Preserve the 36-setting baseline and include a case where all reports depend on one actual source.
