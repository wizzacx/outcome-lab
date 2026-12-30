# EXP-022 — Adaptive timer margins
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.19.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates adaptive timer margins for the Outcome Lab research programme. Extend to 312 held requests, compare per-timer rated bounds to conservative uniform 8 ppm. 110/168 correct, 0/144 late in primary condition; 36 more correct than uniform rule. Joint fault allowed 10 late. Declared maximum rates assumed; no actual device calibration.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: adaptive timer margins.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Extend to 312 held requests, compare per-timer rated bounds to conservative uniform 8 ppm.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Extend to 312 held requests, compare per-timer rated bounds to conservative uniform 8 ppm.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp022` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
110/168 correct, 0/144 late in primary condition; 36 more correct than uniform rule. Joint fault allowed 10 late. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 110 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 801 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Separate ratings recovered 36 more correct approvals than using 8 ppm for all timers. Ten late approvals with an understated limit and clock jump. Test independent checks of device ratings next.
- Three repeats matched Linux. Device ratings gave 110 correct approvals and zero false approvals in the main run. Joint faults caused ten false approvals.

## 5. Limitations and threats to validity
Declared maximum rates assumed; no actual device calibration. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Verify timer ratings independently. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `87867ad44dbabcc81b2bc462d113648cbd1641b6`.
- Reference JSON: `reference/adaptive.json`; SHA-256: `4842bcc88f36ac8752471507f5e356d6e3a7df26fca666762b754e798d43be37`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/adaptive/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-022, release 0.19.0; archived project design/results and local source records (inspected 2026-12-30).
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

Progress saves every 16 cases and at each repeat boundary. A hard interruption can lose the latest 15 progress entries. All completed runs retain each case.

See workloads/adaptive/protocol.md for the frozen design. A001–A104 reuse EXP-021 measurements. A105–A208 and A209–A312 add 1 and 8 ppm grids. Each has 56 on-time and 48 late deliveries. The simulator assigns the rate limit and then drives each timer at the positive or negative extreme. Ratings are synthetic assumptions. The engine does not learn a physical rate from readings. The fixture key is public and only checks internal consistency.

The timer reports no extra uncertainty. The registry supplies the maximum rate error r in parts per million. For elapsed reading e in integer milliseconds and S = 1000000, the latest possible duration is floor((e S + S - 1)/(S - r)). This follows by inverting e ≥ t - ceil(t r / S) for integer true duration t. Nonnegative stop lag makes this check conservative. The clock must also pass.

The planning margin answers a different question. Find the greatest reading whose upper bound fits deadline D. This cutoff is D - ceil((D + 1) r / S). Invert the fastest possible reading at that cutoff, subtract the maximum 250 ms scan delay and compare with D. Take the larger of this lead and twice the reference uncertainty. This covers the assumed steady calibrated clock. It cannot guarantee a result under undisclosed faults.

| Rating | Calculated lead | Smallest tested lead with complete approval | Correct approvals |
|---|---:|---:|---:|
| 1 ppm | 1.115 s | 2 s | 46/56 |
| 4 ppm | 3.707 s | 4 s | 36/56 |
| 8 ppm | 7.163 s | 8 s | 28/56 |

Across 312 held requests, correct approvals were 74 with a uniform 8 ppm limit, 102 with the older fixed 1729 ms allowance and 110 with device ratings. No primary late approvals. When the dock clock jumped two seconds slow, the fixed rule approved 4 late deliveries and the accurate per-device rule approved none. Under the same jump and an inaccurate 1 ppm rating, the adaptive rule approved 10 late deliveries. This fails the stress criterion. No physical devices or live deliveries were measured.

To regenerate both JSON fixtures, copy fixtures.py, calibrate.py, timer.py, evaluate.py and evidence.py into an empty folder and run python3 fixtures.py there. The worker loads scoring labels only after prediction. Each input includes the two alternative certificate conditions for paired comparison.
