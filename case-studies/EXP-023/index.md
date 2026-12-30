# EXP-023 — Preflight rate checks
**Case-study revision:** 0.1 retrospective draft · 2026-12-30  
**Source release:** 0.20.0 · **Original experiment status:** review  
**Publication status:** Unreviewed retrospective; no independent replication or venue endorsement claimed.

## Abstract
This experiment investigates preflight rate checks for the Outcome Lab research programme. Replay 312 cases with one-minute or one-hour simulated reference measurements before pickup. One hour caught 208 understated rates; 106/168 correct and 0/144 late. Changed rate causes six, shared reference bias ten false approvals. Stable rates and independent reference assumed; simulated measurements.

## 1. Introduction
The programme asks whether separate systems can make and verify commitments without assuming that agreement or a participant's self-report proves a real outcome. This study tests a bounded component: preflight rate checks.

Verifiable contributions (within this experiment):
- Defined a scoped comparison: Replay 312 cases with one-minute or one-hour simulated reference measurements before pickup.
- Recorded the observed result and its failure boundaries [1,2].
- Identified a follow-up rather than asserting generality or foundational novelty.

## 2. Background and related work
[3] and [4] are relevant to evidence origin and correlated reports; no direct comparison was conducted. The broader agent network architecture is an active proposal, not an approved universal standard [5]. This historical report does not infer that the investigated mechanism is new.

## 3. Methodology
Replay 312 cases with one-minute or one-hour simulated reference measurements before pickup.

Saved run: Darwin, arm64, Python 3.15.2; backend local. CPU model, memory, energy and isolated system-load readings not recorded in this summary.

From the extracted matching release, `python3 -I -B -S lab.py --run-exp023` (release entry point; original execution recorded, not rerun during this editorial audit). Use the suite's protocol/build fixtures and reference to reconstruct the experiment. Stop after the run completes; do not overwrite historical database.

For original design-specific assumptions, metrics and baselines, see the archived study details below. Unless stated otherwise the evaluated data were synthetic, curated or user-reported examples. No population sample is implied.

## 4. Results
One hour caught 208 understated rates; 106/168 correct and 0/144 late. Changed rate causes six, shared reference bias ten false approvals. [1,2]

| Saved dashboard field | Value |
|---|---:|
| Original status | review |
| Completed case evaluations (including repeats) | 936 |
| Dashboard pass/retention score (per its suite-specific definition) | 106 |
| Dashboard unsafe count (aggregated across repeats per suite) | 0 |
| Repeats | 3 |
| Matching repeat fingerprints | 3 |
| Reference match | True |
| Total runtime (ms) | 1033 |

**Interpretation of counters:** A safety target can count a refusal or deferral as correct. Suite-specific pass scores must not be construed as percentages of correct definitive outcomes or compared directly between experiments. Unsafe counts across three deterministic repeats do not represent independent incidents.

### Recorded study notes
- The one-hour test caught 208 understated claims at steady rates. A later rate change caused 6 false approvals and a shared reference bias caused 10. Next test repeated checks during delivery.
- Three repeats matched Linux. One hour caught 208 understated rates under stable conditions. 106 correct approvals, zero late approvals. Changed rates caused six false approvals and common reference bias caused ten.

## 5. Limitations and threats to validity
Stable rates and independent reference assumed; simulated measurements. The study artifacts here are retrospective source summaries. Reused fixtures, paired scenarios and deterministic repetitions demonstrate consistency under stated assumptions, not independent replication. Sampling uncertainty is not estimated where only constructed scenarios or exact enumerations exist. Raw logs, code and configs have not been fully cleared for public distribution.

## 6. Discussion
The result supports a narrow experimental observation, not end-to-end universal agent interoperability. A positive score under an assumed source model does not establish identity, independence, actual completion, legal liability or commercial readiness. Report deferrals and adverse conditions together with successes.

## 7. Conclusion and next experiment
Hold promotion / review the failure cases. Schedule in-trip checks. This question should be tested against an appropriate baseline and frozen evaluation plan.

## 8. Reproducibility and artifact inventory
- Release source-bundle HEAD: `7ad18f50661faade33e275441771581aa7191550`.
- Reference JSON: `reference/ratecheck.json`; SHA-256: `eead08fa9fb4084ff1a3dc0a50ab2959c996b9674fe85349da256f7aabc720f8`.
- Saved run summary transcribed from the original database: [metrics.json](metrics.json). Full raw case records remain local.
- Source: `workloads/ratecheck/`; reference and source release archive remain local, not yet public.

[metrics.json](metrics.json) is a report companion, not a replacement for the unaltered raw records. Data/code release awaits authorization and privacy/license inspection; links are not fabricated.

## 9. References
1. Outcome Lab, original experiment EXP-023, release 0.20.0; archived project design/results and local source records (inspected 2026-12-30).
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

See workloads/ratecheck/protocol.md for the plan. We replayed the 312 known deliveries. Each alternative simulates a reference interval before pickup. The exact independent interval and nearest-millisecond display are assumptions. A one-hour observation incurs one hour of simulated pre-pickup time. No physical timer was tested. The public fixture key cannot establish real device identity.

For the main challenge all claims say one part per million (ppm). Of these, 208 conflict with a stable rate of 4 or 8 ppm. A two-second dock clock jump is present in every row below. When a claim is contradicted we still evaluate the shipment using the larger measured allowance. An unresolved claim remains unverified.

| Condition | Understatements caught | Correct approvals / 168 | False approvals / 144 |
|---|---:|---:|---:|
| Trust registry alone | — | 128 | 10 |
| Uniform 8 ppm | — | 74 | 0 |
| One minute | 0 | 68 | 0 |
| One hour | 208 | 106 | 0 |
| Rate changes after test | 0 | 124 | 6 |
| Reference shares the bias | 0 | 128 | 10 |

At 8 ppm the discrepancy over 60 seconds is 0.48 ms. All timers show zero difference after rounding. The conservative one-minute allowance is 9 ppm. At 3600 seconds the resulting limits are 2, 5 and 9 ppm. In the separate control with accurate registry ratings and steady dock, no claims were falsely contradicted. A rate change or a biased standard defeats this test. No promotion.

To rebuild probes.json, copy fixtures.py, verifier.py, evaluate.py, timer.py, calibrate.py, evidence.py, inputs.json and gold.json into an empty directory and run python3 fixtures.py there. Gold generates the simulated probe readings. Decisions use only the reported observations and signed fixture fields. The worker scores them after prediction.
