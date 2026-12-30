# EXP-026 — Hidden dependency diagnosis
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.23.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates hidden dependency diagnosis for the Outcome Lab research programme. Compare paired worlds with identical passive readings; introduce eight paired ±10 ms diagnostic probes in a simulated channel. 312/312 controlled pairs separated under limited noise; filtering/common environmental bias still allows ten distinct late approvals. Separation follows constructed assumptions; probe response indicates coupling, not physical independence.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: hidden dependency diagnosis.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare paired worlds with identical passive readings; introduce eight paired ±10 ms diagnostic probes in a simulated channel.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare paired worlds with identical passive readings; introduce eight paired ±10 ms diagnostic probes in a simulated channel.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp026` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
312/312 controlled pairs separated under limited noise; filtering/common environmental bias still allows ten distinct late approvals. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 312 |
| Dashboard unsafe count (aggregated across repeats per suite) | 30 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 1933 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Identical histories could not distinguish shared from independent sources. A controlled probe separated 312 matched pairs. Filtering hid the dependency and copying created false links. Next test weaker and noisy responses on unseen cases.
- 312 of 312 controlled pairs, 10 distinct stress errors. All three repeats matched Linux in 1.93 s.

## 5. Limitations and threats to validity
Separation follows constructed assumptions; probe response indicates coupling, not physical independence. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Vary signal strength/noise. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `6f12a0fbdeaa65648414d57c037cfd345c3abe52`.
- Reference JSON: `reference/dependency.json`; SHA-256: `5672b06868c61ee67b6201e8ce9c4db1b92218bc78f91e47dcd6d7cd0756f7da`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/dependency/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-026, release 0.23.0; archived project design/results and local source records (inspected 2026-12-30).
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

Read workloads/dependency/protocol.md. A case now measures whether BOTH simulated relationships were recognized, rather than counting approved deliveries. The two possible worlds have identical passive readings and opposite source relationships. A rule using only those readings must give the same answer to both. Equal readings alone flag all 312 independent pairs incorrectly.

Each simulated diagnostic adds eight paired observations beyond the 20 routine checks. The simulator shifts one upstream input by plus or minus 10 ms in a separate channel. The response score is the dot product with the command divided by the command energy. The detector sees neither labels nor network names. With noise limited to 2 ms, the clean responses sit on opposite sides of the frozen thresholds by construction. No physical source was perturbed or authenticated.

| Condition | Detector response | Correct approvals | False approvals |
|---|---|---:|---:|
| One reference biased | No link detected | 106 | 0 |
| Separate accurate clocks | No link detected | 106 | 0 |
| Hidden common bias before test | Unchecked | 128 | 10 |
| Hidden common bias, probe visible | Linked | 74 | 0 |
| Shared source filters probe | No link detected | 128 | 10 |
| Independent sources share environmental bias | No link detected | 128 | 10 |
| Independent clocks copy probe | Linked | 74 | 0 |
| Missing or half-strength response | Unresolved | 74 | 0 |

A linked or unresolved result requires the EXP-022 conservative 8 ppm rule in addition to the EXP-025 decision. That assumption is separate from source detection. Pausing every shipment gives zero right and zero false approvals. Filtered and environmental faults affect the same ten late shipments. The safety count deduplicates across alternatives per repeat. Review remains required. Eight probes are simulated under controlled access. A response shows coupling somewhere along the test path. It cannot locate the cause or establish physical independence.

To regenerate diagnostics.json, copy probe.py and windows.json to an empty directory and run python3 probe.py. The archived fixture contains the full probe transcripts. The case records show the matched inputs and the scores for each alternative. The simulator uses public fixture keys only.
