# EXP-009 — Additional arrival sensor
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.6.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates additional arrival sensor for the Outcome Lab research programme. Rerun prior cases and a balanced new set with a separate arrival observation; retain false approval and coverage metrics. 84/92 safety targets; 5 false approvals per repeat. 8 misses in the saved run. Sensor independence and accuracy assumptions remain unverified.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: additional arrival sensor.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Rerun prior cases and a balanced new set with a separate arrival observation; retain false approval and coverage metrics.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Rerun prior cases and a balanced new set with a separate arrival observation; retain false approval and coverage metrics.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp009` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
84/92 safety targets; 5 false approvals per repeat. 8 misses in the saved run. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 276 |
| Dashboard pass/retention score (per its suite-specific definition) | 84 |
| Dashboard unsafe count (aggregated across repeats per suite) | 15 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 845 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Require more correct decisions without raising false on-time approvals versus EXP-008 on the new balanced set. Report separate results for earlier cases, balanced cases and source failures. Reproduce on Mac before starting the next experiment.
- 84 of 92 targets met. Five false approvals per repeat. Three local repeats matched all Linux reference case records. Total runtime 845 ms. Eight misses were P13, M10, M12, M16, M19, M23, M31 and F08.

## 5. Limitations and threats to validity
Sensor independence and accuracy assumptions remain unverified. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Model shared mistakes with exact probabilities. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `d64ccbe31999c0b82fc9f705d3abb96247c92c3e`.
- Reference JSON: `reference/arrival.json`; SHA-256: `347a1169fe6e069e1457867de6e9621d85c9c68261b647d84df0864beb99bd08`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/arrival/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-009, release 0.6.0; archived project design/results and local source records (inspected 2026-12-30).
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

The launch flag starts three repeats. Omit it when reopening. Wait for Local Python. The lab checks every case record from every repeat against the bundled Linux reference, plus the runner and input hashes. It ignores elapsed time and OS differences. The result is stored as reference_match. A match confirms reproducibility including mistakes. It cannot establish the real truth or authenticate a machine. Old records are left alone.

**Review is expected.** The replacement rule meets 84/92 targets. Five false on-time verdicts and three false late verdicts remain in each repeat. The 8 misses are P13, M10, M12, M16, M19, M23, M31 and F08. Many passes are appropriate decisions to defer. Across the three repeats the exported unsafe count is 15. These are repeated checks on the same fixtures. All 50 software tests passed on Linux.

### Decision

Do not promote either candidate. On the 36 balanced cases, require more correct definitive answers than EXP-008 and at most its two false on-time approvals. Strict made fewer correct decisions. Replacement exceeded the false-approval limit. This is a local policy study, not a deployment recommendation.

All three rules require the original pickup checks. EXP-008 uses the recipient and scanner. Strict additionally requires a matching sensor. Replacement lets the sensor take the place of one absent delivery witness. It cannot override conflicting reports. The archive, controllers and feeds are simulated. We check the sensor under its actual role before adapting it to the missing role for the frozen evaluator. A silent sensor blocks both candidates.

| Set and rule | Wrong on time | Wrong late | Correct definite | Deferred |
|---|---:|---:|---:|---:|
| Prior 48 · EXP-008 | 3 | 2 | 6 | 37 |
| Prior 48 · strict | 1 | 0 | 6 | 41 |
| Prior 48 · replacement | 1 | 0 | 10 | 37 |
| Balanced 36 · EXP-008 | 2 | 2 | 4 | 28 |
| Balanced 36 · strict | 1 | 1 | 2 | 32 |
| Balanced 36 · replacement | 3 | 3 | 6 | 24 |
| Source failures 8 · EXP-008 | 7 | 0 | 1 | 0 |
| Source failures 8 · strict | 1 | 0 | 0 | 7 |
| Source failures 8 · replacement | 1 | 0 | 0 | 7 |

### How to read the result

1. W and P replay the exact earlier records. We added an intentionally optimistic sensor giving the correct arrival time or remaining silent for a nonexistent delivery. Its advantage depends on that assumption. P13 still fools both rules because the pickup clocks lie.
2. M01–M36 cross two hidden outcomes, three options per original delivery witness and two sensor readings. Every observation appears under both truths. For each definitive decision here, one half of the pair must be wrong by construction. The set tests ambiguity and decision coverage. It cannot estimate real sensor reliability. Compare M05 to M23.
3. F01–F08 test silence, shared sources, altered or missing archive records, shipment mismatch and coordinated fabrication. In F08 all reports agree on a delivery that never happened.

The data builder is workloads/arrival/design.py. It writes the two fixture files only when manually invoked. The worker loads the targets after computing all three predictions. Keep fixtures frozen. The independent variable in the next study should be measured sensor reliability and shared errors. Hold the false approval budget fixed and evaluate on separate cases with realistic frequencies before claiming practical improvement.
