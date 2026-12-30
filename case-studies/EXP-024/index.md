# EXP-024 — Scheduled reference verification
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.21.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates scheduled reference verification for the Outcome Lab research programme. Compare daily, six-hour and hourly observations during simulated deliveries under distinct rate faults. Hourly blocked five intermittent errors missed by sparse schedules; all schedules missed ten under shared bias. Paired, deliberately timed stress pattern; no real monitoring.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: scheduled reference verification.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Compare daily, six-hour and hourly observations during simulated deliveries under distinct rate faults.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] supplies a provenance vocabulary; [4] studies dependencies between sources. These were not executed as comparative baselines. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Compare daily, six-hour and hourly observations during simulated deliveries under distinct rate faults.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp024` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
Hourly blocked five intermittent errors missed by sparse schedules; all schedules missed ten under shared bias. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 106 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 1185 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- Hourly sampling caught the intermittent error missed by daily and six-hour sampling. All schedules missed shared bias. Next compare truly separate references with correlated failures.
- Three repeats matched Linux. Hourly checks removed five intermittent false approvals but missed ten with shared bias.

## 5. Limitations and threats to validity
Paired, deliberately timed stress pattern; no real monitoring. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Compare two references and shared upstream failure. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `68678d258efa6f18f37b9c0b06800c7adf144f49`.
- Reference JSON: `reference/monitor.json`; SHA-256: `42bb11352d1a5362dd0c7079a3a82664f47c35fa8d003433aee99e9273a57e35`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/monitor/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-024, release 0.21.0; archived project design/results and local source records (inspected 2026-12-30).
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

Read workloads/monitor/protocol.md for the frozen plan. All alternatives retain the one-hour preflight and the two-second dock jump. The dashboard shows the six-hour schedule after a pickup rate change. Each cell below gives correct approvals out of 168 followed by false approvals out of 144.

| Rate pattern | Preflight only | Daily | Every 6 h | Hourly |
|---|---:|---:|---:|---:|
| Speed change at pickup | 124 / 6 | 106 / 0 | 106 / 0 | 106 / 0 |
| Change at hour 61 | 130 / 2 | 98 / 0 | 98 / 0 | 98 / 0 |
| Drift between checks | 126 / 5 | 126 / 5 | 126 / 5 | 106 / 0 |
| Shared bias | 128 / 10 | 128 / 10 | 128 / 10 | 128 / 10 |
| Missing first trip window | 124 / 6 | 0 / 0 | 0 / 0 | 0 / 0 |

Each trip adds 0, 5, 20 or 119 one-hour observations respectively. These are alternative schedules. Monitoring starts at pickup and omits the last partial monitoring period. During intermittent drift, the rate returns to its claimed value for the first hour of every six. This deliberate stress test aligns with both sparse schedules. It does not estimate the prevalence of real faults. The hourly schedule still shares the bias of a faulty reference, and all 312 shipments defer when a required observation is missing. No promotion.

For a change at hour 61 the hourly schedule can detect excess drift at hour 62, the six-hour schedule at hour 67 and daily at hour 73. The offline simulation first generates a complete batch, then each policy reads its scheduled values. First detection is a simulated time of availability. No live intervention or background service is running. The timer integrates the signed rate over the full actual duration including scan delay. The largest measured allowance is applied to the entire trip.

To regenerate windows.json in a fresh folder copy the files from workloads/monitor except windows.json and run python3 fixtures.py. Public fixture keys do not establish physical trust. The recorded case detail includes the first seven readings and schedule outputs. The full signed fixture arrays are in windows.json.
