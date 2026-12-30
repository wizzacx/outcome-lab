# EXP-011 — Dependency flag sensitivity
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.8.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates dependency flag sensitivity for the Outcome Lab research programme. Compare simulated registries with equal headline detection, false alarms and deferrals but different concentration of missed wrong reports. At S06, 0.50304% vs 1.27104% false approvals; both targets met in 12/36 default settings. Simulator provides flags, not independently evaluated detection; exact probability assumptions.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: dependency flag sensitivity.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare simulated registries with equal headline detection, false alarms and deferrals but different concentration of missed wrong reports.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare simulated registries with equal headline detection, false alarms and deferrals but different concentration of missed wrong reports.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp011` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
At S06, 0.50304% vs 1.27104% false approvals; both targets met in 12/36 default settings. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 108 |
| Dashboard pass/retention score (per its suite-specific definition) | 12 |
| Dashboard unsafe count (aggregated across repeats per suite) | 12 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 511 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Hold the EXP-010 observation distribution fixed. Vary declared dependencies and simulated flag errors. Compare matched sensitivity and false alarms with different detection rates on incorrect readings. The simulator supplies the registry flags. No real detector was trained or measured.
- Three repeats matched Linux. Random misses met both targets in 12/36 settings. In S06 the replacement policy gave 0.50304% false approvals with random misses and 1.27104% with concentrated misses.

## 5. Limitations and threats to validity
Simulator provides flags, not independently evaluated detection; exact probability assumptions. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Build graph-based dependency detector. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `e8b9aedee28a04b5ee03927cf13c33c1e175a180`.
- Reference JSON: `reference/registry.json`; SHA-256: `e25d7ad1047faa92eb744ed096c6718b5a7ccfe436a9b22ead941645c608b02d`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/registry/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-011, release 0.8.0; archived project design/results and local source records (inspected 2026-12-30).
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

The launch flag starts three repeats. Omit it to reopen the dashboard later. Wait for Local Python and the Linux reference comparison. Review is expected. The summary grades Random misses across 36 settings. All five profiles are calculated for every setting. This lab does not detect actual dependencies. It measures what would happen under specified registry behaviour.

### Start with S06

Leave the default controls on Replacement, 90% accuracy and 10% shared readings. The original pair each have a 20% chance of being absent. A sensor always reports. Replacement accepts two or three matching reports, including the sensor, and blocks contradictions. The simulated registry can disclose that the witnesses rely on one upstream source. When disclosed, their reports cannot authorize a decision.

The last two registries flag 80% of genuinely shared readings and mistakenly flag 10% of independent ones. They defer exactly 38.9824% of cases in this setting. They differ in which shared readings are missed.

| Registry | Late marked on time, among late deliveries | Correct decisions, all deliveries | Deferred, all deliveries |
|---|---:|---:|---:|
| Random misses | 0.50304% | 60.51456% | 38.9824% |
| Misses concentrated on errors | 1.27104% | 59.74656% | 38.9824% |

The second profile misses every wrong shared reading by construction. It reveals a limit on what can be concluded from a single overall detection rate. This is a stress test, not an estimate of how any real registry behaves.

### Experimental controls

- Reuse the exact inputs, truth labels, arrival policies and 36 settings from EXP-010. Preserve original accuracy, hidden sharing, missingness and equal prior probabilities for on-time and late deliveries. Keep two versions of each observation. The second adds a common parent to the two original sources and the new arrival sensor. No report contents change.
- Run both versions through the original rules before loading truth labels. Labels determine simulation weights and scoring only. Mix the two versions with exact fractions. A flag is simulated, never inferred. The independent calculation in tests/test_registry.py checks all 180 combinations.
- In the concentrated stress test, a wrong shared reading has zero detection probability. A correct shared reading is flagged with probability 0.8 divided by accuracy. This preserves 80% overall detection. It is valid here because all tested accuracies are at least 80%. False alarms are independent of correctness for nonshared readings. The two matched profiles defer the same fraction at every setting.
- True and false flag shares in the raw record use all shipments as denominator. The 80% detection and 10% false alarm probabilities instead condition on the hidden source type. When a type is absent its conditional rate is a model input only.

### Results per repeat on Linux

| Profile | Detection on shared | False alarms on independent | Above risk limit | Meet both targets |
|---|---:|---:|---:|---:|
| No flags, EXP-010 | 0% | 0% | 14 | 20/36 |
| Perfect flags | 100% | 0% | 0 | 14/36 |
| Misses only | 80% | 0% | 4 | 17/36 |
| Random misses | 80% | 10% | 4 | 12/36 |
| Misses concentrated on errors | 80% | 10% | 14 | 11/36 |

The gates remain at most 1% false on-time verdicts among late shipments and at least 50% correct definitive decisions among all shipments. The settings deliberately stress the rules. Counting passes is not a forecast. Random misses produced 20 settings with only low coverage and four missing both targets. The exported unsafe counter is 12 threshold breaches over three repeats. Perfect flags remove all approvals at 100% sharing, including correct ones. More deferrals can reduce risk while reducing useful service.

### Decision and next study

Do not select a registry by aggregate detection alone. Measure detection separately on wrong and correct shared reports against independent ground truth. EXP-012 should test a concrete source-linking rule with labelled source graphs and held-out cases. Measure false links, missed links and their decision impact. Keep source truth hidden from the detector. Publish the assumptions on which fields can be trusted.

All 63 software tests passed on Linux. The simulated controls were exercised against the live test server. Mac and native Chrome reproduction are separate checks.
